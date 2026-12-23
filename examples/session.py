"""Run with python -m examples.session. Writes exclusively to a fresh temporary journal."""

import json
from datetime import date
from pathlib import Path
from runpy import run_path
from tempfile import mkdtemp

from coach.cli import main
from coach.journal import current_session, find_attempt, history, load_session

# A synthetic learner's short submission, kept separate from the real journal.
FIRST = """def contains_duplicate(values):
    seen = set()
    for value in values:
        if value in seen:
            return True
        seen.add(value)
"""
REVISED = FIRST + "    return False\n"
CASES = (([2], False), ([4, 6], False), ([-2, 0, -2], True), ([1, 1], True))


def exercise(root):
    day = date(2026, 1, 5)
    pid = 217

    def run(*args, expected=0):
        if main(["--root", str(root), "--date", str(day), *map(str, args)]) != expected:
            raise RuntimeError(f"demo command failed: {args}")

    def hand_in(code, minutes, version, notes):
        folder = current_session(history(root, day), pid)
        (folder / "work.py").write_text(code, encoding="utf-8")
        (folder / "approach.md").write_text(notes, encoding="utf-8")
        run("submit", pid, "--minutes", minutes)
        attempt = find_attempt(load_session(folder)["versions"], version)
        attempt_folder = folder / attempt["directory"]
        solve = run_path(str(attempt_folder / "solution.py"))["contains_duplicate"]
        failures = [
            f"{values} 应返回 {expected}，实际返回 {solve(values)!r}"
            for values, expected in CASES
            if solve(values) is not expected
        ]
        (attempt_folder / "test_solution.py").write_text(
            "from solution import contains_duplicate\n\n"
            + "\n".join(
                f"def test_case_{index}():\n    assert contains_duplicate({values!r}) is {expected!r}\n"
                for index, (values, expected) in enumerate(CASES)
            ),
            encoding="utf-8",
        )
        run("test", pid, version, expected=int(bool(failures)))
        scores = dict(
            correctness=2 if failures else 4,
            efficiency=4,
            python=3,
            communication=3,
            testing=2 if failures else 4,
        )
        feedback = {
            "scores": scores,
            "evidence": f"{len(CASES) - len(failures)}/{len(CASES)} 个用例通过。"
            + "；".join(failures),
            "time_complexity": "平均 O(n)",
            "space_complexity": "O(n)",
            "strength": "每次检查已见元素后才加入当前值。",
            "mistake": "无重复时隐式返回 None。" if failures else "本轮覆盖的返回路径均通过。",
            "next_change": "逐条检查函数的返回路径。" if failures else "解释内存受限时的取舍。",
            "python_lesson": "函数走到末尾会返回 None，布尔接口需返回明确的布尔值。",
            "comparison": "演示评审从快照和实测用例得出，未读取外部题解。",
        }
        path = root / "feedback.json"
        path.write_text(json.dumps(feedback, ensure_ascii=False), encoding="utf-8")
        run("review", pid, version, path)

    run("init")
    run("start", pid)
    run("hint", pid, "用只有一个元素的输入检查返回值。")
    hand_in(FIRST, 15, "a01", "我想逐个记录见过的数，遇到相同的数就结束。")
    hand_in(REVISED, 19, "a02", "补查遍历结束的情况。平均时间 O(n)，集合最多保存 n 项。")
    day = date(2026, 1, 6)
    run("today")
    run("start", pid, "--redo")
    hand_in(REVISED, 9, "a01", "从空白重做，先验证有重复和无重复两种返回路径。")
    return root / "progress" / "index.html"


if __name__ == "__main__":
    print(exercise(Path(mkdtemp(prefix="leetcode-coach-demo-"))))
