import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import pytest

from coach import journal
from coach.catalog import CATALOG, TOPICS
from coach.cli import main
from coach.reports import best_attempt_labels, performance_view
from coach.scheduler import due_ids, readiness, recommend, summarize
from examples.session import exercise

DAY = date(2026, 1, 5)


def call(root, *args, day=DAY):
    return main(["--root", str(root), "--date", str(day), *map(str, args)])


def attempt_folder(folder, attempt):
    versions = journal.load_session(folder)["versions"]
    return folder / journal.find_attempt(versions, attempt)["directory"]


def test_all_branches_uses_local_history_without_changing_the_checkout(tmp_path, capsys):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True)

    git("init", "-b", "main")
    git("config", "user.name", "Practice Test")
    git("config", "user.email", "practice@example.invalid")
    assert call(tmp_path, "init") == 0
    git("add", "progress")
    git("commit", "-m", "Initialize fixture")
    git("switch", "-c", "practice/0217-contains-duplicate")
    assert call(tmp_path, "start", 217) == 0
    previous = tmp_path / "practice/0217-contains-duplicate/r01"
    (previous / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 217, "--minutes", 5) == 0
    (previous / "attempts").rename(previous / "archive")
    git("add", "practice", "progress")
    git("commit", "-m", "Save history fixture")

    git("switch", "-c", "practice/0049-group-anagrams", "main")
    assert call(tmp_path, "start", 49) == 0
    assert not previous.exists()
    capsys.readouterr()
    assert call(tmp_path, "today", "--all-branches") == 0
    picks = capsys.readouterr().out
    assert "#217 Contains Duplicate" in picks and "#49 Group Anagrams" in picks
    assert call(tmp_path, "report", "--all-branches") == 0
    page = Path(capsys.readouterr().out.strip())
    assert page.is_file()
    snapshot = page.parent.parent / "practice/0217-contains-duplicate/r01/archive/s01/a01/solution.py"
    assert snapshot.read_text() == "value = 1\n"
    assert "report.md#a01" in (page.parent / "growth.md").read_text()
    assert not previous.exists()
    assert "#217 Contains Duplicate" not in (tmp_path / "progress/growth.md").read_text()


def test_full_example(tmp_path):
    page = exercise(tmp_path)
    sessions = journal.history(tmp_path, DAY + timedelta(days=1))
    first, redo = sessions
    v1, v2 = first["versions"]
    assert v1["review"]["solved"] is False and v1["hints"] == 1
    assert v2["review"]["solved"] and not v2["independent"]
    assert redo["versions"][0]["independent"]
    assert (attempt_folder(first["folder"], "a01") / "solution.py").read_bytes() != (
        attempt_folder(first["folder"], "a02") / "solution.py"
    ).read_bytes()
    assert (attempt_folder(first["folder"], "a01") / "approach.md").read_bytes() != (
        attempt_folder(first["folder"], "a02") / "approach.md"
    ).read_bytes()
    report = (first["folder"] / "report.md").read_text()
    assert '### a02' in report
    assert '### a01' in report
    assert '## 思路系列 s01 · 初始思路' in report
    assert not list((first["folder"] / "attempts").rglob("report.md"))
    initial = summarize([first])
    assert initial[217]["due"] == DAY + timedelta(days=1)
    assert recommend([first], DAY + timedelta(days=1))[0][0] == 217
    result = summarize(sessions)
    assert result[217]["due"] == DAY + timedelta(days=4)
    assert not due_ids(result, DAY + timedelta(days=2))
    assert "跨轮首稿 +" in (page.parent / "growth.md").read_text()
    assert "隐式返回 None" in (page.parent / "growth.md").read_text()
    assert 0 < readiness(result) < 100
    # A strong fresh solve moves the next new pick in this pattern to Medium.
    assert CATALOG[recommend(sessions, DAY + timedelta(days=2))[-1][0]]["difficulty"] == "Medium"


def test_dashboard_calendar_keeps_opening_and_submission_dates(tmp_path):
    submit_day = DAY + timedelta(days=2)
    assert call(tmp_path, "init") == 0
    assert call(tmp_path, "start", 1) == 0
    (tmp_path / "practice/0001-two-sum/r01/work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 3, day=submit_day) == 0
    (tmp_path / "practice/0001-two-sum/r01/work.py").write_text("value = 2\n")
    assert call(tmp_path, "submit", 1, "--minutes", 7, day=submit_day) == 0
    assert call(tmp_path, "start", 125, day=submit_day) == 0

    page = (tmp_path / "progress/index.html").read_text()
    assert '<input id="practice-date" type="date">' in page
    assert f'data-started-on="{DAY}" data-submission-dates="{submit_day} {submit_day}"' in page
    assert f'data-started-on="{submit_day}" data-submission-dates=""' in page
    assert 'class="calendar-chart-scroll"' in page
    assert 'id="calendar-heatmap"' in page
    calendar_json = re.search(
        r'<script id="calendar-data" type="application/json">(.*?)</script>', page
    )
    calendar = json.loads(calendar_json.group(1))
    assert calendar[DAY.isoformat()] == {
        "questions": 1,
        "minutes": 0,
        "submissions": 0,
        "problems": [{"id": 1, "title": "Two Sum"}],
    }
    assert calendar[submit_day.isoformat()] == {
        "questions": 2,
        "minutes": 7,
        "submissions": 2,
        "problems": [
            {"id": 1, "title": "Two Sum"},
            {"id": 125, "title": "Valid Palindrome"},
        ],
    }
    assert "position: sticky" in page and "top: .5rem" in page
    assert 'href="../practice/0125-valid-palindrome/r01/work.py"' in page
    assert "失败、错误、跳过和待测记录不会显示" in page


def test_dashboard_compares_only_latest_successful_attempts_by_approach(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    work = folder / "work.py"
    work.write_text("value = 0\n")
    assert call(tmp_path, "submit", 1, "--minutes", 5) == 0
    (attempt_folder(folder, "a01") / "test_solution.py").write_text(
        "from solution import value\n\ndef test_value():\n    assert value == 1\n"
    )
    assert call(tmp_path, "test", 1, "a01") == 1

    work.write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 7) == 0
    (attempt_folder(folder, "a02") / "test_solution.py").write_text(
        "from solution import value\n\ndef test_value():\n    assert value == 1\n"
    )
    assert call(tmp_path, "test", 1, "a02") == 0
    assert call(tmp_path, "series", 1, "双指针 / Two Pointers") == 0

    work.write_text("value = 2\n")
    assert call(tmp_path, "submit", 1, "--minutes", 9) == 0
    (attempt_folder(folder, "a03") / "test_solution.py").write_text(
        "from solution import value\n\ndef test_value():\n    assert value == 2\n"
    )
    assert call(tmp_path, "test", 1, "a03") == 0
    for attempt, time, space in (
        ("a01", "O(n)", "O(n)"),
        ("a02", "O(1)", "O(1)"),
        ("a03", "O(n)", "O(1)"),
    ):
        feedback = {
            "scores": dict.fromkeys(journal.WEIGHTS, 3),
            **{field: "已验证" for field in journal.TEXT_FIELDS},
            "time_complexity": time,
            "space_complexity": space,
        }
        journal.assess(folder, attempt, feedback, DAY)

    assert call(tmp_path, "report") == 0
    page = (tmp_path / "progress/index.html").read_text()
    history = page.split('id="history"', 1)[1].split("</section>", 1)[0]
    assert "1 轮 · 2 种解法 · 3 次提交 · 9 分钟" in history
    assert "2 次尝试 · 7 分钟" in history and "1 次尝试 · 2 分钟" in history
    assert "失败记录" in history and "report.md#a01" in history
    assert "O(1)" in history and "O(n)" in history
    assert history.count('<details class="history-attempt"') == 3
    assert history.count('<details class="history-method"') == 2
    assert history.count('<details class="history-round"') == 1
    for name in ("a01", "a02", "a03"):
        assert f'id="history-1-r01-{name}"' in history
    assert history.count("本次 2 分钟") == 2
    assert "最近测试" in history and "原评分" in history
    section = page.split('id="accepted"', 1)[1].split("</details>", 1)[0]
    assert 'href="#history-1-r01-a02"' in section
    assert "a01" not in section
    assert "a02 → v01" in section and "a03 → v02" in section
    assert "初始思路" in section and "双指针 / Two Pointers" in section
    assert "O(1)" in section and "O(n)" in section
    assert "1/1 通过" in section
    assert "最近一次本地回归测试全部通过" in section


def test_unified_index_tracks_catalog_scope_and_problem_performance(tmp_path):
    page_path = exercise(tmp_path)
    assert call(tmp_path, "start", 1, day=DAY + timedelta(days=1)) == 0
    page = page_path.read_text()

    assert f'data-scope-total="{len(CATALOG)}" data-solved="1"' in page
    assert "第一轮 Roadmap · 全题库 Scope" in page
    assert "数组与哈希" in page and "1/6 已解 · 2 已开始 · 1 进行中" in page
    assert "#42 Trapping Rain Water" in page
    assert "全部提交快照 · 3 次" in page
    assert "分项趋势需要至少 4 次新格式评审" in page
    assert 'id="scope-search"' in page and 'id="due-only"' in page
    assert 'data-status="in-progress"' in page
    assert 'data-status="reviewed-unresolved"' in page
    assert page.count('data-filter-row data-topic=') >= len(CATALOG)
    assert "最近 7 天 · 练习节奏" in page


def test_performance_tracker_adds_accessible_score_trend_after_four_reviews(tmp_path):
    sessions = []
    for index in range(4):
        review = {
            "day": f"2026-01-0{index + 1}",
            "report_scores": {"solution": 70 + index, "interview": 60 + index},
            "scores": dict.fromkeys(
                ("correctness", "efficiency", "python", "communication", "testing"),
                3,
            ),
            "solved": True,
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
        }
        attempt = {
            "name": f"a{index + 1:02}",
            "version": f"v{index + 1:02}",
            "directory": Path(f"attempts/s01/a{index + 1:02}"),
            "series_id": "s01",
            "series_title": "Test",
            "minutes": 5 + index,
            "hints": 0,
            "status": "successful",
            "latest_run": None,
            "review": review,
        }
        sessions.append(
            {
                "problem": 1,
                "day": review["day"],
                "folder": tmp_path / "practice/0001-two-sum/r01",
                "versions": [attempt],
            }
        )

    page = performance_view(
        sessions,
        tmp_path,
        {1: {"state": "solved", "due": False, "href": "https://example.invalid"}},
    )

    assert 'role="img" aria-labelledby="score-chart-title score-chart-description"' in page
    assert "答案 70/100 · 面试 60/100" in page
    assert "答案分（实线）" in page and "面试分（虚线）" in page
    assert "<h3>正确性</h3><strong>3.0/4</strong>" in page


def test_clean_start_and_spoiler_gate(tmp_path, capsys):
    assert call(tmp_path, "init") == call(tmp_path, "today") == 0
    output = capsys.readouterr().out
    assert "Two Sum" in output and "doocs" not in output
    page = (tmp_path / "progress/index.html").read_text()
    assert "doocs/leetcode" not in page and "灵茶精选</a>" not in page
    assert "https://leetcode.com/problems/two-sum/description/" in page
    assert "https://leetcode.cn/problems/" not in page
    assert call(tmp_path, "start", 1) == 0
    problem = tmp_path / "practice/0001-two-sum"
    card = (problem / "README.md").read_text()
    assert card.startswith("# LeetCode #1 · Two Sum · 两数之和\n")
    assert "https://leetcode.com/problems/two-sum/description/" in card
    assert "### Round 1" in card and f"开始于 {DAY} · 普通练习" in card
    assert "[继续作答](r01/work.py)" in card and "[思路](r01/approach.md)" in card
    assert "本轮尚未保存提交" in card
    assert not (problem / "r01/STATUS.md").exists()
    assert not (problem / "r01/README.md").exists()
    assert call(tmp_path, "refs", 1) == call(tmp_path, "submit", 1, "--minutes", 5) == 1
    assert call(tmp_path, "start", 99999) == 1
    assert readiness({}) is None
    assert len(CATALOG) >= 50 and len(TOPICS) == 11


def test_retries_concurrent_snapshot_and_resume(tmp_path):
    call(tmp_path, "init")
    call(tmp_path, "start", 1)
    folder = tmp_path / "practice/0001-two-sum/r01"
    (folder / "work.py").write_text("def attempt():\n    pass\n")
    assert call(tmp_path, "start", 1, day=DAY + timedelta(days=1)) == 0
    assert not folder.with_name("r02").exists()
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
    assert (attempt_folder(folder, "a01") / "solution.py").exists()
    (folder / "work.py").write_text("def second():\n    return 2\n")
    assert call(tmp_path, "submit", 1, "--minutes", 12) == 0
    assert (attempt_folder(folder, "a01") / "solution.py").read_text() == "def attempt():\n    pass\n"


def test_submissions_keep_their_day_across_a_multiday_round(tmp_path):
    tomorrow = DAY + timedelta(days=1)
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    assert call(tmp_path, "start", 1, day=tomorrow) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    for number, day in enumerate([DAY, tomorrow, tomorrow], 1):
        (folder / "work.py").write_text(f"value = {number}\n")
        (folder / "approach.md").write_text(f"notes {number}\n")
        assert call(tmp_path, "submit", 1, "--minutes", number, day=day) == 0

    session, = journal.history(tmp_path, tomorrow)
    assert session["day"] == DAY.isoformat()
    assert [v["submitted_on"] for v in session["versions"]] == [
        DAY.isoformat(), tomorrow.isoformat(), tomorrow.isoformat()
    ]
    assert [v["name"] for v in journal.history(tmp_path, DAY)[0]["versions"]] == ["a01"]
    assert (attempt_folder(folder, "a01") / "solution.py").read_text() == "value = 1\n"
    assert (attempt_folder(folder, "a02") / "approach.md").read_text() == "notes 2\n"
    assert f"{tomorrow}　0 次成功提交" in (tmp_path / "progress/dashboard.md").read_text()
    assert f"[a03](r01/report.md#a03)|{tomorrow}" in (folder.parent / "README.md").read_text()


def test_submission_comment_preserves_draft_and_snapshot_bytes(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    work = folder / "work.py"
    header = b"#!/usr/bin/env python3\r\n# coding: latin-1\r\n"
    body = b"label = 'caf\xe9'"
    code = header + body
    work.write_bytes(header + b"# Coach: Round r01, Version v01\r\n" + body)
    first = datetime.fromisoformat("2026-01-05T14:30:00-05:00")
    assert journal.submit(folder, 8, DAY, submitted_at=first) == "a01"
    first_header = (
        b"# Coach: Round r01, Attempt a01; Submitted 2026-01-05 14:30:00-05:00; "
        b"Active 8 min; Status: pending\r\n"
    )
    assert work.read_bytes() == header + first_header + body
    assert (attempt_folder(folder, "a01") / "solution.py").read_bytes() == code
    assert journal.read(attempt_folder(folder, "a01") / "submission.json")["submitted_at"] == first.isoformat()
    second = first + timedelta(minutes=1)
    assert journal.submit(folder, 9, DAY, submitted_at=second) == "a01"
    assert work.read_bytes() == header + first_header + body
    assert not (attempt_folder(folder, "a01").parent / "a02").exists()

    work.write_bytes(work.read_bytes().replace(b"label", b"name"))
    assert journal.submit(folder, 9, DAY, submitted_at=second) == "a02"
    second_header = (
        b"# Coach: Round r01, Attempt a02; Submitted 2026-01-05 14:31:00-05:00; "
        b"Active 9 min; Status: pending\r\n"
    )
    assert work.read_bytes() == header + second_header + body.replace(b"label", b"name")
    assert (attempt_folder(folder, "a02") / "solution.py").read_bytes() == code.replace(b"label", b"name")


def test_approach_series_group_attempts_and_start_new_series(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 125) == 0
    folder = tmp_path / "practice/0125-valid-palindrome/r01"
    for number in range(1, 4):
        (folder / "work.py").write_text(f"value = {number}\n")
        (folder / "approach.md").write_text(f"思路 {number}\n")
        assert call(tmp_path, "submit", 125, "--minutes", number) == 0

    original = {
        name: (attempt_folder(folder, name) / "solution.py").read_bytes()
        for name in ("a01", "a02", "a03")
    }
    work_before_migration = (folder / "work.py").read_bytes()
    assert call(tmp_path, "series", 125, "筛选后反转 / Filter and Reverse", "--from", "a01") == 0
    assert (folder / "work.py").read_bytes() == work_before_migration
    assert (folder / "attempts/s01-filter-and-reverse/a01").is_dir()
    assert (folder / "attempts/s01-filter-and-reverse/a02").is_dir()
    assert not (folder / "attempts/a01").exists()
    assert journal.load_session(folder)["series"] == [
        {
            "id": "s01",
            "title": "筛选后反转 / Filter and Reverse",
            "starts_at": "a01",
            "directory": "s01-filter-and-reverse",
        },
    ]
    (folder / "series.json").unlink()
    for name in original:
        metadata_path = attempt_folder(folder, name) / "submission.json"
        metadata = journal.read(metadata_path)
        metadata.pop("series_id")
        journal.write(metadata_path, metadata)
    assert call(tmp_path, "series", 125, "筛选后反转 / Filter and Reverse", "--from", "a01") == 0
    assert call(tmp_path, "series", 125, "双指针 / Two Pointers", "--from", "a03") == 0
    assert (folder / "attempts/s02-two-pointers/a03").is_dir()

    session = journal.load_session(folder)
    assert [attempt["series_id"] for attempt in session["versions"]] == [
        "s01", "s01", "s02",
    ]
    assert [attempt["series_title"] for attempt in session["versions"]] == [
        "筛选后反转 / Filter and Reverse",
        "筛选后反转 / Filter and Reverse",
        "双指针 / Two Pointers",
    ]
    assert {
        name: (attempt_folder(folder, name) / "solution.py").read_bytes()
        for name in original
    } == original

    report = (folder / "report.md").read_text()
    assert "## 思路系列 s02 · 双指针 / Two Pointers" in report
    assert "## 思路系列 s01 · 筛选后反转 / Filter and Reverse" in report
    assert report.index("## 思路系列 s02") < report.index("## 思路系列 s01")
    assert "[a03](#a03)" in report and "### a03" in report
    problem_index = (folder.parent / "README.md").read_text()
    assert "#### 思路系列 s02 · 双指针 / Two Pointers · 1 次尝试" in problem_index
    assert "#### 思路系列 s01 · 筛选后反转 / Filter and Reverse · 2 次尝试" in problem_index
    assert "思路系列 s02 · 双指针 / Two Pointers" in (
        tmp_path / "progress/growth.md"
    ).read_text()

    assert call(tmp_path, "series", 125, "字符分类优化 / Character Optimization") == 0
    (folder / "work.py").write_text("value = 4\n")
    assert call(tmp_path, "submit", 125, "--minutes", 4) == 0
    session = journal.load_session(folder)
    assert session["versions"][-1]["name"] == "a04"
    assert session["versions"][-1]["series_id"] == "s03"
    assert session["series"][-1] == {
        "id": "s03",
        "title": "字符分类优化 / Character Optimization",
        "starts_at": "a04",
        "directory": "s03-character-optimization",
    }


def test_series_directories_use_ascii_slugs_and_migrate_old_names(tmp_path):
    assert journal._series_directory_name("s01", "双指针 / Two Pointers") == "s01-two-pointers"
    assert journal._series_directory_name("s02", "初始思路") == "s02"
    assert journal._series_directory_name("s03", "Café / Sliding Window") == "s03-cafe-sliding-window"

    assert call(tmp_path, "init") == call(tmp_path, "start", 125) == 0
    folder = tmp_path / "practice/0125-valid-palindrome/r01"
    journal.start_series(folder, "双指针 / Two Pointers")
    (folder / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 125, "--minutes", 5) == 0

    current = folder / "attempts/s01-two-pointers"
    legacy = folder / "attempts/s01-双指针-two-pointers"
    snapshot = (current / "a01/solution.py").read_bytes()
    current.rename(legacy)
    metadata = journal.read(folder / "series.json")
    metadata["series"][0]["directory"] = legacy.name
    journal.write(folder / "series.json", metadata)

    journal.migrate_attempts(folder)

    assert not legacy.exists()
    assert (current / "a01/solution.py").read_bytes() == snapshot
    assert journal.read(folder / "series.json")["series"][0]["directory"] == current.name


def test_load_session_ignores_non_numeric_attempt_directory_suffix(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 125) == 0
    folder = tmp_path / "practice/0125-valid-palindrome/r01"
    (folder / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 125, "--minutes", 5) == 0

    backup = attempt_folder(folder, "a01").parent / "a01-backup"
    backup.mkdir()
    (backup / "submission.json").write_text("{}\n")

    assert [attempt["name"] for attempt in journal.load_session(folder)["versions"]] == ["a01"]


def test_submit_rejects_symlinked_series_directory(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 125) == 0
    folder = tmp_path / "practice/0125-valid-palindrome/r01"
    series = journal.start_series(folder, "双指针 / Two Pointers")
    outside = tmp_path / "outside"
    outside.mkdir()
    (folder / "attempts").mkdir()
    (folder / "attempts" / series["directory"]).symlink_to(outside, target_is_directory=True)
    (folder / "work.py").write_text("value = 1\n")

    with pytest.raises(ValueError, match="符号链接"):
        journal.submit(folder, 5, DAY)

    assert not list(outside.iterdir())


def test_migrate_attempts_rejects_symlinked_attempts_directory(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 125) == 0
    folder = tmp_path / "practice/0125-valid-palindrome/r01"
    (folder / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 125, "--minutes", 5) == 0

    attempt = attempt_folder(folder, "a01")
    legacy = folder / "a01"
    attempt.rename(legacy)
    attempt.parent.rmdir()
    (folder / "attempts").rmdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (folder / "attempts").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="符号链接"):
        journal.migrate_attempts(folder)

    assert (legacy / "solution.py").is_file()
    assert not list(outside.iterdir())


def test_legacy_attempts_can_be_grouped_without_changing_snapshots(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    (folder / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 5) == 0
    snapshot = (attempt_folder(folder, "a01") / "solution.py").read_bytes()
    metadata_path = attempt_folder(folder, "a01") / "submission.json"
    metadata = journal.read(metadata_path)
    metadata.pop("series_id")
    journal.write(metadata_path, metadata)
    (folder / "series.json").unlink()

    assert call(tmp_path, "report") == 0
    assert "## 未归类的旧尝试" in (folder / "report.md").read_text()
    assert call(tmp_path, "series", 1, "筛选后反转", "--from", "a01") == 0
    session = journal.load_session(folder)
    assert session["versions"][0]["series_id"] == "s01"
    assert (attempt_folder(folder, "a01") / "solution.py").read_bytes() == snapshot


def test_starting_series_migrates_legacy_version_directories(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    (folder / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 5) == 0

    old_attempt = attempt_folder(folder, "a01")
    legacy = folder / "v01"
    old_attempt.rename(legacy)
    metadata_path = legacy / "submission.json"
    metadata = journal.read(metadata_path)
    metadata["name"] = "v01"
    metadata.pop("series_id")
    journal.write(metadata_path, metadata)
    (folder / "series.json").unlink()

    assert call(tmp_path, "series", 1, "两数之和 hash lookup", "--from", "a01") == 0
    assert not legacy.exists()
    assert (attempt_folder(folder, "a01") / "solution.py").read_text() == "value = 1\n"
    series = journal.read(folder / "series.json")["series"][0]
    assert series["starts_at"] == "a01"
    assert series["directory"] == "s01-hash-lookup"


def test_migrate_legacy_round_preserves_submission(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    numbered = tmp_path / "practice/0001-two-sum/r01"
    legacy = numbered.with_name(DAY.isoformat())
    numbered.rename(legacy)
    (legacy / "work.py").write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 5, "--session", DAY) == 0
    old_attempt = attempt_folder(legacy, "a01")
    old_metadata = old_attempt / "submission.json"
    metadata = journal.read(old_metadata)
    del metadata["submitted_on"]
    metadata["name"] = "v01"
    journal.write(old_metadata, metadata)
    old_attempt.rename(legacy / "v01")

    assert call(tmp_path, "migrate") == call(tmp_path, "migrate") == 0
    assert not legacy.exists()
    assert not (numbered / "v01").exists()
    migrated_attempt = attempt_folder(numbered, "a01")
    assert journal.read(migrated_attempt / "submission.json") == dict(
        metadata, name="a01", legacy_name="v01"
    )
    assert (migrated_attempt / "solution.py").read_text() == "value = 1\n"
    assert "提交日期未记录" in (numbered.parent / "README.md").read_text()
    assert call(tmp_path, "refs", 1, "--session", "r01") == 0


def test_problem_index_links_every_round_and_migrates_old_card_notes(tmp_path):
    exercise(tmp_path)
    problem = tmp_path / "practice/0217-contains-duplicate"
    first = problem / "r01"
    legacy = first / "README.md"
    legacy.write_text(
        journal._problem_intro(217)
        + "- 作答：[work.py](work.py) · 思路：[approach.md](approach.md)\n\n"
        + "## 学习者补充\n\n保留这条自定义记录及[原草稿](work.py)。\n"
    )
    status = first / "STATUS.md"
    status.write_text(
        "# r01 · 练习状态\n\n"
        "[题目首页](../README.md) · [作答](work.py) · [思路](approach.md)\n\n"
        "结果前的补充。\n\n"
        "<!-- coach:results:start -->\n"
        "旧成绩单索引\n"
        "<!-- coach:results:end -->\n\n"
        "结果后的补充。\n"
    )
    (first / "notes.md").write_text("# 笔记\n\n原有笔记。\n")
    second = problem / "r02"
    previous = second / "SUBMISSIONS.md"
    previous.write_text("# r02 · 提交与评审\n\n保留第二轮的补充。\n")
    index_path = problem / "README.md"
    index_path.write_text(index_path.read_text() + "\n题目补充。\n")
    assert call(tmp_path, "migrate", day=DAY + timedelta(days=1)) == 0
    assert not legacy.exists() and not status.exists() and not previous.exists()
    migrated = (first / "notes.md").read_text()
    assert "原有笔记。" in migrated
    assert "保留这条自定义记录及[原草稿](work.py)。" in migrated
    assert "结果前的补充。" in migrated and "结果后的补充。" in migrated
    assert "官方题目" not in migrated and "旧成绩单索引" not in migrated
    assert "保留第二轮的补充。" in (second / "notes.md").read_text()
    index = index_path.read_text()
    assert index.count("官方题目") == 1 and "题目补充。" in index
    assert "### Round 1" in index and "### Round 2" in index
    assert "[笔记](r01/notes.md)" in index and "[笔记](r02/notes.md)" in index
    assert "(r01/report.md#a01)" in index and "(r02/report.md#a01)" in index
    assert '(../README.md#round-1)' in (first / "report.md").read_text()
    assert '(../README.md#round-2)' in (second / "report.md").read_text()
    assert call(tmp_path, "migrate", day=DAY + timedelta(days=1)) == 0
    assert index_path.read_text() == index
    assert (first / "notes.md").read_text() == migrated


def test_migrate_attempts_directory_preserves_records_and_updates_links(tmp_path):
    exercise(tmp_path)
    folder = tmp_path / "practice/0217-contains-duplicate/r01"
    attempts = folder / "attempts"
    saved = {p.relative_to(attempts): p.read_bytes() for p in attempts.rglob("*") if p.is_file()}
    second_path = attempt_folder(folder, "a02").relative_to(attempts)
    legacy = folder / "archive"
    attempts.rename(legacy)
    attempts.mkdir()
    partial = attempts / second_path
    partial.parent.mkdir(parents=True)
    (legacy / second_path).rename(partial)
    assert call(tmp_path, "migrate", day=DAY + timedelta(days=1)) == 0
    assert not legacy.exists()
    assert all((attempts / name).read_bytes() == data for name, data in saved.items())
    report = (folder / "report.md").read_text()
    first_path = attempt_folder(folder, "a01").relative_to(folder).as_posix()
    second_path = attempt_folder(folder, "a02").relative_to(folder).as_posix()
    assert f"({quote(first_path)}/solution.py)" in report
    assert f"({quote(second_path)}/solution.py)" in report
    assert call(tmp_path, "migrate", day=DAY + timedelta(days=1)) == 0


def test_reviews_retries_validation_and_escaping(tmp_path):
    exercise(tmp_path)
    folder = tmp_path / "practice/0217-contains-duplicate/r01"
    review = journal.read(attempt_folder(folder, "a01") / "review.json")
    assert journal.assess(folder, "a01", review, DAY) == review
    with pytest.raises(ValueError):
        journal.assess(folder, "a01", dict(review, evidence="覆盖旧记录"), DAY)
    (folder / "work.py").write_text("return_value = 1\n")
    with pytest.raises(ValueError):
        journal.submit(folder, 12, DAY)
    name = journal.submit(folder, 22, DAY)
    with pytest.raises(ValueError):
        journal.assess(folder, name, dict(review, scores={}), DAY)
    with pytest.raises(ValueError):
        journal.assess(folder, name, dict(review, evidence=" "), DAY)
    journal.assess(folder, name, dict(review, evidence="<script>alert(1)</script>"), DAY)
    assert call(tmp_path, "report") == 0
    assert "&lt;script&gt;alert" in (tmp_path / "progress/growth.md").read_text()
    assert "alert(1)" not in (tmp_path / "progress/index.html").read_text()


def test_intervals_and_fallback_refs(tmp_path, capsys):
    exercise(tmp_path)
    folder = tmp_path / "practice/0217-contains-duplicate/r02"
    prior = journal.read(attempt_folder(folder, "a01") / "review.json")
    due = DAY + timedelta(days=4)
    for gap in [7, 14, 30, 30]:
        assert call(tmp_path, "start", 217, "--redo", day=due) == 0
        current = journal.current_session(journal.history(tmp_path, due), 217)
        (current / "work.py").write_bytes((attempt_folder(folder, "a01") / "solution.py").read_bytes())
        assert call(tmp_path, "submit", 217, "--minutes", 9, day=due) == 0
        (
            attempt_folder(current, "a01") / "test_solution.py"
        ).write_bytes((attempt_folder(folder, "a01") / "test_solution.py").read_bytes())
        assert call(tmp_path, "test", 217, "a01", day=due) == 0
        data = tmp_path / "input.json"
        data.write_text(json.dumps(prior))
        assert call(tmp_path, "review", 217, "a01", data, day=due) == 0
        profiles = summarize(journal.history(tmp_path, due))
        due = due + timedelta(days=gap)
        assert profiles[217]["due"] == due
    assert call(tmp_path, "refs", 217, day=due) == 0
    assert "灵茶精选索引未收录此题" in capsys.readouterr().out


def test_mock_evidence_and_new_problem_selection(tmp_path):
    exercise(tmp_path)
    day = DAY + timedelta(days=2)
    assert call(tmp_path, "start", 49, "--mock", day=day) == 0
    folder = tmp_path / "practice/0049-group-anagrams/r01"
    assert journal.read(folder / "start.json")["mode"] == "mock"
    (folder / "work.py").write_text("def sample():\n    pass\n")
    name = journal.submit(folder, 42, day)
    (attempt_folder(folder, name) / "test_solution.py").write_text(
        "from solution import sample\n\ndef test_sample():\n    assert sample() is None\n"
    )
    assert call(tmp_path, "test", 49, name, day=day) == 0
    feedback = journal.read(
        attempt_folder(tmp_path / "practice/0217-contains-duplicate/r02", "a01")
        / "review.json"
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
        assert any("一" <= c <= "鿿" for c in p["title_zh"])
        assert journal._problem_intro(p["id"]).startswith(
            f"# LeetCode #{p['id']} · {p['title']} · {p['title_zh']}\n"
        )
        assert p["difficulty"] in {"Easy", "Medium", "Hard"}
        assert f"/{p['id']:04}." in p["doocs"]
        assert p["doocs"].startswith("https://github.com/doocs/leetcode/tree/")
        if p["endless"]:
            assert f"/problems/{p['slug']}/" in p["endless"]


def test_snapshot_tests_are_recorded_and_rendered_in_answer_card(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    (folder / "work.py").write_text(
        "class Solution:\n"
        "    def twoSum(self, nums, target):\n"
        "        return [0, 0] if nums == [3, 3] else [0, 1]\n",
        encoding="utf-8",
    )
    version = journal.submit(folder, 12, DAY)
    scorecard = folder / "report.md"
    assert "还没有测试记录" in scorecard.read_text()
    (attempt_folder(folder, version) / "test_solution.py").write_text(
        "from solution import Solution\n"
        "\n"
        "def test_regular_pair():\n"
        "    assert Solution().twoSum([2, 7], 9) == [0, 1]\n"
        "\n"
        "def test_repeated_values_use_distinct_indices(request):\n"
        "    result = Solution().twoSum([3, 3], 6)\n"
        "    request.node.user_properties.extend([('input', '[3, 3], 6'),\n"
        "        ('expected', '[0, 1]'), ('actual', repr(result))])\n"
        "    assert result[0] != result[1]\n",
        encoding="utf-8",
    )

    assert call(tmp_path, "test", 1, version) == 1
    result = journal.read(attempt_folder(folder, version) / "test-results.json")["runs"][0]
    assert result["status"] == "failed"
    assert (result["passed"], result["failed"], result["errors"]) == (1, 1, 0)
    assert result["cases"][1]["name"] == "test_repeated_values_use_distinct_indices"
    assert result["cases"][1]["actual"] == "[0, 0]"
    assert "|[3, 3], 6|" in scorecard.read_text()
    assert "|[0, 1]|" in scorecard.read_text()
    assert "|[0, 0]|" in scorecard.read_text()

    feedback = {
        "scores": dict.fromkeys(journal.WEIGHTS, 3),
        **{field: "已验证的评审记录" for field in journal.TEXT_FIELDS if field != "evidence"},
        "evidence": "观察到 <tag> 和 &，应作为评语内容显示。",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
    }
    journal.assess(folder, version, feedback, DAY)
    card = (folder.parent / "README.md").read_text(encoding="utf-8")
    assert "1/2 通过 · 1 失败" in card
    assert "|❌ 失败记录|" in card
    assert "Status: failed" in (folder / "work.py").read_text()
    assert f"原评分（未分项）　{version} 75/100" in card
    assert card.count("<!-- coach:rounds:start -->") == 1
    rendered = scorecard.read_text()
    summary = "<details><summary>查看全部 2 个测试用例</summary>"
    table, after = rendered.split(summary, 1)[1].split("</details>", 1)
    assert "> **💡 下一步**" in rendered
    assert "[!TIP]" not in rendered
    assert "|regular pair|" in table and "❌ 失败" in table
    assert "> **未通过的用例**" in after
    assert "|用例|输入|预期返回值|你的返回值|耗时|结果|" in rendered
    assert "test_repeated_values_use_distinct_indices" not in rendered
    assert "|regular pair|" in rendered
    assert '❌ 失败' in rendered
    assert '✅ 通过' in rendered
    assert "75/100" in rendered
    assert "观察到 &lt;tag&gt; 和 &amp;" in rendered
    assert "<tag>" not in rendered
    assert f"r01/report.md#{version}" in card
    legacy = folder / "report.html"
    legacy.write_text('<!doctype html><a href="../README.md#round-1">返回</a><article id="a01">')
    scorecard.unlink()
    assert call(tmp_path, "report") == 0
    assert not legacy.exists()
    assert scorecard.read_text() == rendered
    dashboard = (tmp_path / "progress/index.html").read_text()
    growth = (tmp_path / "progress/growth.md").read_text()
    assert f"report.md#{version}" in growth
    assert "失败记录 · 1/2 通过 · 1 失败" in growth
    assert 'href="growth.md">查看详细记录' in dashboard
    assert "1/2 通过 · 1 失败" in dashboard
    assert "test_repeated_values_use_distinct_indices" not in dashboard
    assert (
        f"r01/report.md#{version})|{DAY}|12 分钟|❌ 失败记录|1/2 通过 · 1 失败|{DAY}|O(n)|O(n)|—|—|"
        in card
    )


def test_success_requires_all_tests_to_pass_and_retests_keep_the_version(tmp_path):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    work = folder / "work.py"
    work.write_text("value = 1\n")
    assert call(tmp_path, "submit", 1, "--minutes", 5) == 0
    assert journal.load_session(folder)["versions"][0]["status"] == "pending"

    tests = attempt_folder(folder, "a01") / "test_solution.py"
    passing = "from solution import value\n\ndef test_value():\n    assert value == 1\n"
    tests.write_text(passing + "\ndef test_other():\n    assert value == 2\n")
    assert call(tmp_path, "test", 1, "a01") == 1
    tests.write_text("import pytest\n" + passing + "\ndef test_other():\n    pytest.skip('missing fixture')\n")
    assert call(tmp_path, "test", 1, "a01") == 1
    runs = journal.read(attempt_folder(folder, "a01") / "test-results.json")["runs"]
    assert [run["status"] for run in runs] == ["failed", "failed"]
    assert runs[1]["exit_code"] == 0 and runs[1]["skipped"] == 1
    assert journal.load_session(folder)["versions"][0]["version"] is None

    work.write_text("value = 2\n")
    assert call(tmp_path, "submit", 1, "--minutes", 7) == 0
    (attempt_folder(folder, "a02") / "test_solution.py").write_text(passing.replace("== 1", "== 2"))
    assert call(tmp_path, "test", 1, "a02") == 0
    assert call(tmp_path, "test", 1, "v01") == 0
    attempts = journal.load_session(folder)["versions"]
    assert [(a["name"], a["version"]) for a in attempts] == [("a01", None), ("a02", "v01")]
    assert "Attempt a02, Version v01" in work.read_text()
    report = (folder / "report.md").read_text()
    assert "[a02 → v01](#a02)" in report and "[a01](#a01)" in report
    second, first = report.split("\n### a01\n")
    assert "### a02\n\n<details><summary>✅ 1/1 通过 · 待评审" in second
    assert first.startswith("\n<details><summary>❌")
    for section in (second, first):
        assert section.count("<details>") == section.count("</details>") >= 2
        assert section.rindex("</details>") > section.index("等待教练评审")
    first_path = attempt_folder(folder, "a01").relative_to(folder).as_posix()
    second_path = attempt_folder(folder, "a02").relative_to(folder).as_posix()
    first_link = quote(first_path)
    second_link = quote(second_path)
    assert f"{first_link}/solution.py" in first and f"{second_link}/" not in first
    assert f"{second_link}/solution.py" in second and f"{first_link}/" not in second
    assert (attempt_folder(folder, "a01") / "solution.py").read_text() == "value = 1\n"
    assert f"{DAY}　1 次成功提交 · 1 次失败尝试" in (tmp_path / "progress/dashboard.md").read_text()

    work.write_text("value = 3\n")
    assert call(tmp_path, "submit", 1, "--minutes", 8) == 0
    (attempt_folder(folder, "a03") / "test_solution.py").write_text(passing.replace("== 1", "== 3"))
    assert call(tmp_path, "test", 1, "a03") == 0
    assert "Attempt a03, Version v02" in work.read_text()


def test_test_command_requires_snapshot_cases(tmp_path, capsys):
    assert call(tmp_path, "init") == call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    (folder / "work.py").write_text("class Solution:\n    pass\n", encoding="utf-8")
    version = journal.submit(folder, 5, DAY)

    assert call(tmp_path, "test", 1, version) == 1
    assert "没有 test_*.py" in capsys.readouterr().err
    assert not (attempt_folder(folder, version) / "test-results.json").exists()


@pytest.mark.parametrize("supplement", [True, False])
def test_report_scores_preserve_review_and_round_once(tmp_path, supplement):
    assert call(tmp_path, "init") == 0
    assert call(tmp_path, "start", 1) == 0
    folder = tmp_path / "practice/0001-two-sum/r01"
    journal.assist(folder, "first")
    journal.assist(folder, "second")
    with (folder / "work.py").open("a") as draft:
        draft.write("if True:\n    # Implement your solution here.\n    value = 1\n")
    name = journal.submit(folder, 12, DAY)
    feedback = {"scores": dict.fromkeys(journal.WEIGHTS, 4), **dict.fromkeys(journal.TEXT_FIELDS, "ok")}
    if supplement:
        journal.assess(folder, name, feedback, DAY)
    rubric = {
        "deductions": [
            {"category": "clarity", "line": 4, "points": 3, "reason": "a|b"},
            {"category": "clarity", "line": 1, "points": 1, "reason": "draft comment"},
            {"category": "style", "line": 3, "points": 1, "reason": "legacy comment"},
        ],
        "communication": {"points": 8, "reason": "short"},
        "testing": {"points": 5, "reason": "one"},
        "timing": {"points": 3, "reason": "time"},
    }
    feedback["rubric"] = rubric
    result = journal.assess(folder, name, feedback, DAY)
    assert result["score"] == 88
    rating = result["report_scores"]
    assert rating["solution"] == 97 and rating["independence"] == 10
    assert rating["raw"] == 74.5 and rating["interview"] == 75
    assert journal.assess(folder, name, feedback, DAY) == result
    page = (folder / "report.md").read_text()
    assert "draft comment" not in page and "legacy comment" not in page
    assert len(journal.read(attempt_folder(folder, "a01") / "review.json")["rubric"]["deductions"]) == 3
    assert "solution.py#L4" in page and "a&#124;b" in page
    card = (folder.parent / "README.md").read_text()
    assert "|🔵 答案质量|🟣 面试表现|" in card
    assert "|**97/100**|**75/100**|" in card
    assert "原评分（未分项）" not in card
    rubric["deductions"][0]["points"] = 11
    with pytest.raises(ValueError, match="维度范围"):
        journal.assess(folder, name, feedback, DAY)
    rubric["deductions"] = []
    with pytest.raises(ValueError, match="已复盘"):
        journal.assess(folder, name, feedback, DAY)


def test_bilingual_heading_migration_preserves_personal_notes(tmp_path):
    path = tmp_path / "README.md"
    path.write_text("# LeetCode #217 · Contains Duplicate\n\nMy notes\n")
    journal._update_problem_index(tmp_path, 217)
    first = path.read_text()
    assert first.startswith("# LeetCode #217 · Contains Duplicate · 存在重复元素\n\nMy notes\n")
    journal._update_problem_index(tmp_path, 217)
    assert path.read_text() == first
    path.write_text("# My custom heading\n")
    journal._update_problem_index(tmp_path, 217)
    assert path.read_text().startswith("# My custom heading\n")


def test_problem_history_includes_drafts_and_redos(tmp_path):
    page_path = exercise(tmp_path)
    day = DAY + timedelta(days=1)
    assert call(tmp_path, "start", 49, day=day) == 0
    page = page_path.read_text()
    history = page.split('id="history"', 1)[1].split("</section>", 1)[0]
    assert 'href="#history"' in page
    assert "2 轮 · 1 种解法 · 3 次提交 · 28 分钟" in history
    assert "1 轮 · 0 种解法 · 0 次提交 · 0 分钟" in history
    assert "尚未提交" in history
    assert 'id="accepted"' in history
    calendar = page.split('id="calendar"', 1)[1].split("</section>", 1)[0]
    assert 'id="activity"' in calendar and 'id="log"' in calendar
    assert page.index('id="history"') < page.index('id="coach"')
    assert history.index('id="history-217"') < history.index('id="history-49"')
    assert 'data-number="217" data-start="2026-01-05"' in history
    assert "Contains Duplicate 存在重复元素" in history
    assert f'{CATALOG[217]["topic"]} · 第 1 题 · 首练 <time datetime="2026-01-05">2026-01-05</time>' in history
    assert '第 2 题 · 首练 <time datetime="2026-01-06">2026-01-06</time>' in history
    assert 'id="history-order"' in history and 'id="history-search"' in history
    problem = history.split('id="history-217"', 1)[1]
    assert problem.index("r02") < problem.index("r01")


def test_best_attempt_labels():
    def attempt(name, solution, interview, status="successful"):
        scores = {"solution": solution, "interview": interview}
        return {"name": name, "status": status, "review": {"report_scores": scores}}

    attempts = [
        attempt("a01", 98, 85), attempt("a02", 98, 80), attempt("a03", 95, 92),
        attempt("a04", 100, 100, "failed"), attempt("a05", 100, 100, "pending"),
        {"name": "a06", "status": "successful", "review": None},
        {"name": "a07", "status": "successful", "review": {"score": 100}},
    ]
    assert best_attempt_labels(attempts) == {
        "a01": "并列答案最高", "a02": "并列答案最高", "a03": "面试最高",
    }
    assert best_attempt_labels(attempts[:1]) == {"a01": "答案最高 · 面试最高"}
    assert best_attempt_labels(attempts[3:]) == {}
