"""One dated sitting per problem. Snapshots and reviews are write-once under the CLI lock."""

import json
import os
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from .catalog import CATALOG, url

WEIGHTS = {"correctness": 40, "efficiency": 20, "python": 15, "communication": 15, "testing": 10}
TEXT_FIELDS = (
    "evidence",
    "time_complexity",
    "space_complexity",
    "strength",
    "mistake",
    "next_change",
    "python_lesson",
    "comparison",
)


def read(path):
    return json.loads(path.read_text("utf-8"))


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str):
        content = json.dumps(content, indent=2, ensure_ascii=False) + "\n"
    with NamedTemporaryFile(dir=path.parent, prefix=".coach-tmp-", delete=False) as tmp:
        try:
            tmp.write(content.encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


@contextmanager
def locked(root):
    import fcntl

    with (root / ".coach.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def directory(root, pid, day):
    return root / "practice" / f"{pid:04}-{CATALOG[pid]['slug']}" / day.isoformat()


def begin(folder, pid, day, mode):
    if not (folder / "start.json").exists():
        folder.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=folder.parent, prefix=".coach-tmp-") as staging:
            staged = Path(staging) / "session"
            write(staged / "start.json", {"problem": pid, "day": day.isoformat(), "mode": mode})
            write(staged / "work.py", "# Write your approach and Python implementation here.\n")
            write(staged / "approach.md", "")
            staged.rename(folder)
    card = folder / "README.md"
    if not card.exists():
        problem = CATALOG[pid]
        write(
            card,
            f"# LeetCode #{pid} · {problem['title']}\n\n"
            f"- 官方题目：[打开 LeetCode #{pid}]({url(problem)})\n"
            f"- 难度：{problem['difficulty']}\n"
            f"- 方向：{problem['topic']}\n"
            f"- 约束：{problem['constraints']}\n"
            "- 作答：[work.py](work.py) · 思路：[approach.md](approach.md)\n",
        )
    return folder / "work.py"


def load_session(folder):
    session = read(folder / "start.json")
    versions = []
    for path in sorted(folder.glob("v[0-9]*"), key=lambda p: int(p.name[1:])):
        v = read(path / "submission.json")
        v["review"] = read(path / "review.json") if (path / "review.json").exists() else None
        versions.append(v)
    session.update(versions=versions, folder=folder)
    return session


def history(root, day):
    sessions = [
        load_session(p.parent)
        for p in (root / "practice").glob("*/*/start.json")
        if p.parent.name <= day.isoformat()
    ]
    return sorted(sessions, key=lambda s: (s["day"], s["problem"]))


def assistance(folder):
    return read(folder / "assistance.json") if (folder / "assistance.json").exists() else []


def assist(folder, message, reveal=False):
    events = assistance(folder)
    if not message.strip():
        raise ValueError("请记录实际给出的提示或查阅的资料")
    hints = sum(e["kind"] == "hint" for e in events)
    if not reveal and hints >= 3:
        raise ValueError("本轮已记录三级提示")
    events.append({"kind": "reference" if reveal else "hint", "text": message})
    write(folder / "assistance.json", events)


def submit(folder, minutes):
    code = (folder / "work.py").read_bytes()
    if not any(line.strip() and not line.lstrip().startswith(b"#") for line in code.splitlines()):
        raise ValueError("请先在 work.py 留下自己的尝试")
    notes_path = folder / "approach.md"
    notes = notes_path.read_bytes() if notes_path.exists() else b""
    versions = load_session(folder)["versions"]
    events = assistance(folder)
    if versions:
        last = versions[-1]
        previous = folder / last["name"]
        old_notes_path = previous / "approach.md"
        old_notes = old_notes_path.read_bytes() if old_notes_path.exists() else b""
        if (previous / "solution.py").read_bytes() == code and notes == old_notes:
            return last["name"]
        if last["review"] is None:
            raise ValueError("请先复盘上一次已保存的提交，再保存修改版")
        if minutes < last["minutes"]:
            raise ValueError("同轮累计用时不能减少")
    if minutes < 1:
        raise ValueError("用时应为正整数分钟")
    name = f"v{len(versions) + 1:02}"
    with TemporaryDirectory(dir=folder, prefix=".coach-tmp-") as staging:
        staged = Path(staging) / name
        staged.mkdir()
        (staged / "solution.py").write_bytes(code)
        (staged / "approach.md").write_bytes(notes)
        write(
            staged / "submission.json",
            {
                "name": name,
                "minutes": minutes,
                "hints": sum(e["kind"] == "hint" for e in events),
                "independent": not events and not versions,
                "consulted": any(e["kind"] == "reference" for e in events),
            },
        )
        staged.rename(folder / name)
    return name


def assess(folder, version, feedback, day):
    versions = load_session(folder)["versions"]
    target = next((v for v in versions if v["name"] == version), None)
    if not target:
        raise ValueError("找不到指定提交版本")
    if not isinstance(feedback, dict):
        raise ValueError("评审输入必须是 JSON 对象")
    scores = feedback.get("scores")
    if (
        not isinstance(scores, dict)
        or set(scores) != set(WEIGHTS)
        or any(type(n) is not int or not 0 <= n <= 4 for n in scores.values())
    ):
        raise ValueError("scores 必须包含五项 0–4 整数评分")
    if any(not isinstance(feedback.get(k), str) or not feedback[k].strip() for k in TEXT_FIELDS):
        raise ValueError(f"请补全评审字段 {', '.join(TEXT_FIELDS)}")
    # Only persist the specified fields. Identical reviews can be safely retried.
    review = {k: feedback[k] for k in ("scores", *TEXT_FIELDS)}
    if target["review"]:
        if all(target["review"][k] == v for k, v in review.items()):
            return target["review"]
        raise ValueError("该版本已复盘，历史记录已保留")
    quality = round(sum(scores[k] * w / 4 for k, w in WEIGHTS.items()))
    penalty = target["hints"] * 6 + (20 if target["consulted"] else 0)
    review.update(
        day=day.isoformat(),
        quality=quality,
        score=max(0, quality - penalty),
        solved=scores["correctness"] == 4,
    )
    write(folder / version / "review.json", review)
    return review


def current_session(root, pid, day, session_day=None):
    if session_day and session_day > day:
        raise ValueError("作答日期不能晚于记录日期")
    if session_day:
        folder = directory(root, pid, session_day)
    else:
        matches = sorted(directory(root, pid, day).parent.glob("*/start.json"))
        matches = [p for p in matches if date.fromisoformat(p.parent.name) <= day]
        if not matches:
            raise ValueError("请先 start 开始此题")
        folder = matches[-1].parent
    if not (folder / "start.json").is_file():
        raise ValueError("找不到该轮练习")
    return folder
