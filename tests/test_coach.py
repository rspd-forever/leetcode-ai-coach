import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pytest

from coach import journal
from coach.catalog import CATALOG, TOPICS
from coach.cli import main
from coach.scheduler import due_ids, readiness, recommend, summarize
from examples.session import exercise

DAY = date(2026, 1, 5)


def call(root, *args, day=DAY):
    return main(["--root", str(root), "--date", str(day), *map(str, args)])


def test_full_example(tmp_path):
    page = exercise(tmp_path)
    sessions = journal.history(tmp_path, DAY + timedelta(days=1))
    first, redo = sessions
    v1, v2 = first["versions"]
    assert v1["review"]["solved"] is False and v1["hints"] == 1
    assert v2["review"]["solved"] and not v2["independent"]
    assert redo["versions"][0]["independent"]
    assert (first["folder"] / "v01/solution.py").read_bytes() != (
        first["folder"] / "v02/solution.py"
    ).read_bytes()
    assert (first["folder"] / "v01/approach.md").read_bytes() != (
        first["folder"] / "v02/approach.md"
    ).read_bytes()
    initial = summarize([first])
    assert initial[217]["due"] == DAY + timedelta(days=1)
    assert recommend([first], DAY + timedelta(days=1))[0][0] == 217
    result = summarize(sessions)
    assert result[217]["due"] == DAY + timedelta(days=4)
    assert not due_ids(result, DAY + timedelta(days=2))
    assert "跨轮首稿 +" in page.read_text()
    assert "隐式返回 None" in (page.parent / "growth.md").read_text()
    assert 0 < readiness(result) < 100
    # A strong fresh solve moves the next new pick in this pattern to Medium.
    assert CATALOG[recommend(sessions, DAY + timedelta(days=2))[-1][0]]["difficulty"] == "Medium"


def test_clean_start_and_spoiler_gate(tmp_path, capsys):
    assert call(tmp_path, "init") == call(tmp_path, "today") == 0
    output = capsys.readouterr().out
    assert "Two Sum" in output and "doocs" not in output
    page = (tmp_path / "progress/index.html").read_text()
    assert "doocs/leetcode" not in page and "灵茶精选</a>" not in page
    assert "https://leetcode.com/problems/two-sum/description/" in page
    assert "https://leetcode.cn/problems/" not in page
    assert call(tmp_path, "start", 1) == 0
    card = (tmp_path / "practice/0001-two-sum" / DAY.isoformat() / "README.md").read_text()
    assert "LeetCode #1" in card
    assert "https://leetcode.com/problems/two-sum/description/" in card
    assert call(tmp_path, "refs", 1) == call(tmp_path, "submit", 1, "--minutes", 5) == 1
    assert call(tmp_path, "start", 99999) == 1
    assert readiness({}) is None
    assert len(CATALOG) >= 50 and len(TOPICS) == 11


def test_retries_concurrent_snapshot_and_resume(tmp_path):
    call(tmp_path, "init")
    call(tmp_path, "start", 1)
    folder = journal.directory(tmp_path, 1, DAY)
    (folder / "work.py").write_text("def attempt():\n    pass\n")
    assert call(tmp_path, "start", 1, day=DAY + timedelta(days=1)) == 0
    assert not journal.directory(tmp_path, 1, DAY + timedelta(days=1)).exists()
    for n in range(3):
        assert call(tmp_path, "hint", 1, f"提示 {n + 1}") == 0
    assert call(tmp_path, "hint", 1, "第四次") == 1
    assert call(tmp_path, "consult", 1, "看过题解") == 0
    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(lambda _: call(tmp_path, "submit", 1, "--minutes", 10), range(2))) == [
            0,
            0,
        ]
    assert len(journal.load_session(folder)["versions"]) == 1
    assert call(tmp_path, "refs", 1) == 0
    assert call(tmp_path, "init") == 0
    assert (folder / "v01/solution.py").exists()
    (folder / "work.py").write_text("def second():\n    return 2\n")
    assert call(tmp_path, "submit", 1, "--minutes", 12) == 1


def test_reviews_retries_validation_and_escaping(tmp_path):
    exercise(tmp_path)
    folder = journal.directory(tmp_path, 217, DAY)
    review = journal.read(folder / "v01/review.json")
    assert journal.assess(folder, "v01", review, DAY) == review
    with pytest.raises(ValueError):
        journal.assess(folder, "v01", dict(review, evidence="覆盖旧记录"), DAY)
    (folder / "work.py").write_text("return_value = 1\n")
    with pytest.raises(ValueError):
        journal.submit(folder, 12)
    name = journal.submit(folder, 22)
    with pytest.raises(ValueError):
        journal.assess(folder, name, dict(review, scores={}), DAY)
    with pytest.raises(ValueError):
        journal.assess(folder, name, dict(review, evidence=" "), DAY)
    journal.assess(folder, name, dict(review, evidence="<script>alert(1)</script>"), DAY)
    assert call(tmp_path, "report") == 0
    assert "&lt;script&gt;alert" in (tmp_path / "progress/index.html").read_text()


def test_intervals_and_fallback_refs(tmp_path, capsys):
    exercise(tmp_path)
    folder = journal.directory(tmp_path, 217, DAY + timedelta(days=1))
    prior = journal.read(folder / "v01/review.json")
    due = DAY + timedelta(days=4)
    for gap in [7, 14, 30, 30]:
        assert call(tmp_path, "start", 217, day=due) == 0
        current = journal.directory(tmp_path, 217, due)
        (current / "work.py").write_bytes((folder / "v01/solution.py").read_bytes())
        assert call(tmp_path, "submit", 217, "--minutes", 9, day=due) == 0
        data = tmp_path / "input.json"
        data.write_text(json.dumps(prior))
        assert call(tmp_path, "review", 217, "v01", data, day=due) == 0
        profiles = summarize(journal.history(tmp_path, due))
        due = due + timedelta(days=gap)
        assert profiles[217]["due"] == due
    assert call(tmp_path, "refs", 217, day=due) == 0
    assert "灵茶精选索引未收录此题" in capsys.readouterr().out


def test_mock_evidence_and_new_problem_selection(tmp_path):
    exercise(tmp_path)
    day = DAY + timedelta(days=2)
    assert call(tmp_path, "start", 49, "--mock", day=day) == 0
    folder = journal.directory(tmp_path, 49, day)
    assert journal.read(folder / "start.json")["mode"] == "mock"
    (folder / "work.py").write_text("def sample():\n    pass\n")
    name = journal.submit(folder, 42)
    feedback = journal.read(
        journal.directory(tmp_path, 217, DAY + timedelta(days=1)) / "v01/review.json"
    )
    journal.assess(folder, name, feedback, day)
    sessions = journal.history(tmp_path, day)
    score = readiness(summarize(sessions))
    new_pick = recommend(sessions, day)[0]
    assert new_pick[0] != 49 and new_pick[1] == "按学习路线探索"
    sessions[-1]["mode"] = "practice"
    assert score - readiness(summarize(sessions)) == 5


def test_catalog_unique_and_reference_integrity():
    from coach.catalog import DATA

    rows = journal.read(DATA / "catalog.json")
    assert len(rows) == len(CATALOG) == len({row["slug"] for row in rows})
    for p in rows:
        assert p["difficulty"] in {"Easy", "Medium", "Hard"}
        assert f"/{p['id']:04}." in p["doocs"]
        assert p["doocs"].startswith("https://github.com/doocs/leetcode/tree/")
        if p["endless"]:
            assert f"/problems/{p['slug']}/" in p["endless"]


def test_snapshot_tests_are_recorded_and_rendered_in_answer_card(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = journal.directory(tmp_path, 1, DAY)
    (folder / "work.py").write_text(
        "class Solution:\n"
        "    def twoSum(self, nums, target):\n"
        "        return [0, 0] if nums == [3, 3] else [0, 1]\n",
        encoding="utf-8",
    )
    version = journal.submit(folder, 12)
    (folder / version / "test_solution.py").write_text(
        "from solution import Solution\n"
        "\n"
        "def test_regular_pair():\n"
        "    assert Solution().twoSum([2, 7], 9) == [0, 1]\n"
        "\n"
        "def test_repeated_values_use_distinct_indices():\n"
        "    result = Solution().twoSum([3, 3], 6)\n"
        "    assert result[0] != result[1]\n",
        encoding="utf-8",
    )

    assert call(tmp_path, "test", 1, version) == 1
    result = journal.read(folder / version / "test-results.json")["runs"][0]
    assert (result["passed"], result["failed"], result["errors"]) == (1, 1, 0)
    assert result["cases"][1]["name"] == "test_repeated_values_use_distinct_indices"

    feedback = {
        "scores": dict.fromkeys(journal.WEIGHTS, 3),
        **{field: "已验证的评审记录" for field in journal.TEXT_FIELDS},
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
    }
    journal.assess(folder, version, feedback, DAY)
    card = (folder / "README.md").read_text(encoding="utf-8")
    assert "1 通过 · 1 失败" in card
    assert "test_repeated_values_use_distinct_indices" in card
    assert "75/100" in card
    assert "时间复杂度：O(n)" in card
    assert card.count("<!-- coach:results:start -->") == 1


def test_test_command_requires_snapshot_cases(tmp_path, capsys):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = journal.directory(tmp_path, 1, DAY)
    (folder / "work.py").write_text("class Solution:\n    pass\n", encoding="utf-8")
    version = journal.submit(folder, 5)

    assert call(tmp_path, "test", 1, version) == 1
    assert "没有 test_*.py" in capsys.readouterr().err
    assert not (folder / version / "test-results.json").exists()
