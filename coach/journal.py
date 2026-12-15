"""Numbered practice rounds, frozen attempts, and versions earned by passing tests."""

import json
import os
import re
from codecs import BOM_UTF8
from contextlib import contextmanager
from html import escape
from pathlib import Path
from stat import S_IMODE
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
RESULTS_START = "<!-- coach:results:start -->"
RESULTS_END = "<!-- coach:results:end -->"
SOURCE_ENCODING = re.compile(rb"^[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+")
SUBMISSION_COMMENT = re.compile(
    rb"^# Coach: Round (?:r\d+|\d{4}-\d{2}-\d{2}), (?:Version v\d+|Attempt a\d+(?:, Version v\d+)?)"
    rb"(?:; Submitted [^\r\n]+; Active \d+ min)?"
    rb"(?:; Status: (?:pending|successful|failed))?\r?\n"
)
SUBMISSION_LABELS = {"pending": "待测试", "successful": "提交成功", "failed": "失败记录"}


def read(path):
    return json.loads(path.read_text("utf-8"))


def write(path, content, *, mode=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, (str, bytes)):
        content = json.dumps(content, indent=2, ensure_ascii=False) + "\n"
    with NamedTemporaryFile(dir=path.parent, prefix=".coach-tmp-", delete=False) as tmp:
        try:
            if mode is not None:
                os.fchmod(tmp.fileno(), mode)
            tmp.write(content.encode() if isinstance(content, str) else content)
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


def problem_directory(root, pid):
    return root / "practice" / f"{pid:04}-{CATALOG[pid]['slug']}"


def next_round(problem_folder):
    numbers = [int(p.name[1:]) for p in problem_folder.glob("r[0-9]*") if p.name[1:].isdigit()]
    return problem_folder / f"r{max(numbers, default=0) + 1:02}"


def migrate(root):
    moved = []
    for start in sorted((root / "practice").glob("*/*/start.json")):
        folder = start.parent
        if folder.name == read(start)["day"]:
            target = next_round(folder.parent)
            folder.rename(target)
            moved.append((folder, target))
            folder = target
        moved.extend(migrate_attempts(folder))
    return moved


def migrate_attempts(folder):
    moved = []
    attempts = load_session(folder)["versions"]
    next_number = next_version_number(attempts)
    for attempt in attempts:
        if not attempt["name"].startswith("v"):
            continue
        old = folder / attempt["name"]
        target = folder / f"a{old.name[1:]}"
        if target.exists():
            raise ValueError(f"无法迁移 {old.name}：{target.name} 已存在")
        results = old / "test-results.json"
        if results.exists() and not attempt["version"]:
            data = read(results)
            first_pass = next((run for run in data["runs"] if test_status(run) == "successful"), None)
            if first_pass is not None:
                first_pass["version"] = f"v{next_number:02}"
                next_number += 1
                write(results, data)
        metadata_path = old / "submission.json"
        metadata = read(metadata_path)
        if metadata["name"] != target.name:
            metadata["legacy_name"] = metadata["name"]
            metadata["name"] = target.name
            write(metadata_path, metadata)
        old.rename(target)
        moved.append((old, target))
    if moved and (folder / "README.md").is_file():
        update_card(folder)
        last = load_session(folder)["versions"][-1]
        work = folder / "work.py"
        if work.is_file():
            draft = work.read_bytes()
            header, body = _draft_parts(draft)
            if draft != header + body:
                _mark_draft(folder, work, draft, header, body, last)
    return moved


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


def load_session(folder, through=None):
    session = read(folder / "start.json")
    versions = []
    paths = (p.parent for p in folder.glob("[av][0-9]*/submission.json") if p.parent.name[1:].isdigit())
    for path in sorted(paths, key=lambda p: int(p.name[1:])):
        v = read(path / "submission.json")
        v["name"] = path.name
        if through and v.get("submitted_on", session["day"]) > through:
            continue
        results = path / "test-results.json"
        runs = read(results)["runs"] if results.exists() else []
        if through:
            runs = [run for run in runs if run["day"] <= through]
        v["status"] = test_status(runs[-1]) if runs else "pending"
        v["version"] = next((run["version"] for run in runs if "version" in run), None)
        v["review"] = read(path / "review.json") if (path / "review.json").exists() else None
        if through and v["review"] and v["review"]["day"] > through:
            v["review"] = None
        if v["review"]:
            v["review"]["solved"] = (
                v["status"] == "successful" and v["review"]["scores"]["correctness"] == 4
            )
        versions.append(v)
    session.update(versions=versions, folder=folder)
    return session


def history(root, day):
    sessions = [
        load_session(p.parent, day.isoformat())
        for p in (root / "practice").glob("*/*/start.json")
        if read(p)["day"] <= day.isoformat()
    ]
    return sorted(
        sessions,
        key=lambda s: (s["day"], s["problem"], int(s["folder"].name[1:])
                       if s["folder"].name.startswith("r") else 0),
    )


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


def test_status(result):
    all_passed = (
        result["exit_code"] == 0 and result["passed"] > 0
        and not (result["failed"] or result["errors"] or result["skipped"])
    )
    return "successful" if all_passed else "failed"


def next_version_number(attempts):
    return max((int(a["version"][1:]) for a in attempts if a["version"]), default=0) + 1


def find_attempt(attempts, selector):
    attempt = next(
        (a for a in attempts if selector in (f"a{a['name'][1:]}", a["version"])), None
    )
    if not attempt:
        raise ValueError("找不到指定尝试或成功版本")
    return attempt


def attempt_label(attempt):
    name = f"a{attempt['name'][1:]}"
    return f"{name} → {attempt['version']}" if attempt.get("version") else name


def record_test_run(folder, version, result, day):
    versions = load_session(folder)["versions"]
    attempt = find_attempt(versions, version)
    version = attempt["name"]
    path = folder / version / "test-results.json"
    data = read(path) if path.exists() else {"runs": []}
    if not isinstance(data, dict) or not isinstance(data.get("runs"), list):
        raise ValueError(f"{path} 中的测试记录格式无效")
    run = {
        **result,
        "command": f"python -m coach test {read(folder / 'start.json')['problem']} {version}",
        "day": day.isoformat(),
        "status": test_status(result),
    }
    if run["status"] == "successful" and not attempt["version"]:
        run["version"] = f"v{next_version_number(versions):02}"
    data["runs"].append(run)
    write(path, data)
    update_card(folder)
    if version == versions[-1]["name"]:
        work = folder / "work.py"
        draft = work.read_bytes()
        header, body = _draft_parts(draft)
        updated = dict(attempt, status=run["status"], version=run.get("version", attempt["version"]))
        _mark_draft(folder, work, draft, header, body, updated)
    return run


def _md(value):
    return escape(str(value)).replace("|", r"\|").replace("\r\n", "\n").replace("\n", "<br>")


def _card_results(folder, session):
    lines = ["## 提交与评审", ""]
    for version in session["versions"]:
        name = version["name"]
        submitted = version.get("submitted_on", "提交日期未记录")
        lines.extend([f"### {attempt_label(version)} · {submitted} · {version['minutes']} 分钟", ""])
        lines.extend([f"**状态：{SUBMISSION_LABELS[version['status']]}**", ""])
        lines.extend([
            f"[查看 HTML 成绩单]({name}/report.html) · [代码快照]({name}/solution.py)"
            f" · [当时的思路]({name}/approach.md)",
            "",
        ])
        results_path = folder / name / "test-results.json"
        if results_path.exists():
            runs = read(results_path)["runs"]
            test_files = sorted((folder / name).glob("test_*.py"))
            links = " · ".join(f"[{path.name}]({name}/{path.name})" for path in test_files)
            lines.extend(
                [
                    f"- 测试文件：{links} · [完整运行记录]({name}/test-results.json)",
                    "",
                ]
            )
            for index, run in enumerate(runs, 1):
                lines.extend(
                    [
                        f"#### 测试第 {index} 次 · {run['day']} · {SUBMISSION_LABELS[test_status(run)]}",
                        "",
                        f"**{run['passed']} 通过 · {run['failed']} 失败 · "
                        f"{run['errors']} 错误 · {run['skipped']} 跳过**",
                        f"- 运行命令：`{run['command']}`",
                        "",
                        "|用例|结果|耗时（秒）|",
                        "|---|---|---:|",
                    ]
                )
                for case in run["cases"]:
                    outcome = {
                        "passed": "通过",
                        "failed": "失败",
                        "error": "错误",
                        "skipped": "跳过",
                    }.get(case["outcome"], case["outcome"])
                    lines.append(
                        f"|{_md(case['name'])}|{outcome}|"
                        f"{case['duration_seconds']:.3f}|"
                    )
                failures = [case for case in run["cases"] if case["detail"]]
                if failures:
                    lines.extend(["", "失败详情："])
                    for case in failures:
                        lines.append(f"- `{_md(case['name'])}`：{_md(case['detail'])}")
                lines.append("")
                lines.append("")
        else:
            lines.append("- 测试：尚未运行。")

        review = version["review"]
        if review:
            scores = review["scores"]
            lines.extend(
                [
                    "",
                    f"- 评分：**{review['score']}/100**（作品质量 {review['quality']}/100）"
                    f" · {'已解' if review['solved'] else '尚未通过'}",
                    f"- 五项：正确性 {scores['correctness']}/4 · 效率 {scores['efficiency']}/4 · "
                    f"Python {scores['python']}/4 · 沟通 {scores['communication']}/4 · "
                    f"测试 {scores['testing']}/4",
                    f"- 时间复杂度：{_md(review['time_complexity'])}",
                    f"- 空间复杂度：{_md(review['space_complexity'])}",
                ]
            )
            for key, label in (
                ("evidence", "测试证据"),
                ("strength", "做得好的地方"),
                ("mistake", "主要问题"),
                ("next_change", "可改进项"),
                ("python_lesson", "Python 笔记"),
                ("comparison", "参考与取舍"),
            ):
                lines.append(f"- **{label}：**{_md(review[key])}")
        else:
            lines.append("- Review：等待评审。")
        lines.append("")
    return "\n".join(lines).rstrip()


def update_card(folder):
    from .attempt_report import render_attempt

    session = load_session(folder)
    for attempt in session["versions"]:
        render_attempt(folder, session["problem"], attempt)
    path = folder / "README.md"
    content = path.read_text("utf-8")
    section = f"{RESULTS_START}\n{_card_results(folder, session)}\n{RESULTS_END}"
    if RESULTS_START in content and RESULTS_END in content:
        start = content.index(RESULTS_START)
        end = content.index(RESULTS_END, start) + len(RESULTS_END)
        content = content[:start] + section + content[end:]
    else:
        content = content.rstrip() + "\n\n" + section + "\n"
    if content != path.read_text("utf-8"):
        write(path, content)


def _draft_parts(source):
    """Keep the BOM, shebang, and encoding declaration ahead of the coach comment."""
    bom = BOM_UTF8 if source.startswith(BOM_UTF8) else b""
    source = source[len(bom):]
    first, newline, rest = source.partition(b"\n")
    header = b""
    if first.startswith(b"#!") or SOURCE_ENCODING.match(first):
        header = first + newline
    if (not first.strip() or first.lstrip().startswith(b"#")) and SOURCE_ENCODING.match(rest):
        second, newline, _ = rest.partition(b"\n")
        header = first + b"\n" + second + newline
    return bom + header, SUBMISSION_COMMENT.sub(b"", source[len(header):], count=1)


def submit(folder, minutes, day, *, submitted_at=None):
    migrate_attempts(folder)
    work = folder / "work.py"
    draft = work.read_bytes()
    header, body = _draft_parts(draft)
    code = header + body
    if not any(
        line.strip() and not line.lstrip().startswith(b"#")
        for line in code.removeprefix(BOM_UTF8).splitlines()
    ):
        raise ValueError("请先在 work.py 留下自己的尝试")
    notes_path = folder / "approach.md"
    notes = notes_path.read_bytes() if notes_path.exists() else b""
    session = load_session(folder)
    versions = session["versions"]
    submitted_on = day.isoformat()
    if minutes < 1:
        raise ValueError("用时应为正整数分钟")
    if submitted_on < session["day"]:
        raise ValueError("提交日期不能早于本轮开始日期")
    events = assistance(folder)
    if versions:
        last = versions[-1]
        previous = folder / last["name"]
        old_notes_path = previous / "approach.md"
        old_notes = old_notes_path.read_bytes() if old_notes_path.exists() else b""
        last_day = last.get("submitted_on", session["day"])
        if submitted_on < last_day:
            raise ValueError("提交日期不能早于上一个版本")
        if (
            submitted_on == last_day
            and (previous / "solution.py").read_bytes() == code
            and notes == old_notes
        ):
            return _finish_submission(folder, work, draft, header, body, last)
        if minutes < last["minutes"]:
            raise ValueError("同轮累计用时不能减少")
    number = max((int(v["name"][1:]) for v in versions), default=0) + 1
    name = f"a{number:02}"
    metadata = {
        "name": name,
        "submitted_on": submitted_on,
        "minutes": minutes,
        "hints": sum(e["kind"] == "hint" for e in events),
        "independent": not events and not versions,
        "consulted": any(e["kind"] == "reference" for e in events),
    }
    if submitted_at is not None and submitted_at.date() == day:
        metadata["submitted_at"] = submitted_at.isoformat(timespec="seconds")
    with TemporaryDirectory(dir=folder, prefix=".coach-tmp-") as staging:
        staged = Path(staging) / name
        staged.mkdir()
        (staged / "solution.py").write_bytes(code)
        (staged / "approach.md").write_bytes(notes)
        write(staged / "submission.json", metadata)
        staged.rename(folder / name)
    return _finish_submission(folder, work, draft, header, body, metadata)


def _finish_submission(folder, work, draft, header, body, version):
    update_card(folder)
    _mark_draft(folder, work, draft, header, body, version)
    return version["name"]


def _mark_draft(folder, work, draft, header, body, version):
    newline = b"\r\n" if b"\r\n" in draft else b"\n"
    submitted = version.get("submitted_at", version.get("submitted_on", "unrecorded"))
    submitted = submitted.replace("T", " ", 1)
    earned = f", Version {version['version']}" if version.get("version") else ""
    comment = (
        f"# Coach: Round {folder.name}, Attempt a{version['name'][1:]}{earned}; "
        f"Submitted {submitted}; Active {version['minutes']} min; "
        f"Status: {version.get('status', 'pending')}"
    ).encode() + newline
    updated = header + comment + body
    if updated != draft and work.read_bytes() == draft:
        write(work, updated, mode=S_IMODE(work.stat().st_mode))


def assess(folder, version, feedback, day):
    versions = load_session(folder)["versions"]
    target = find_attempt(versions, version)
    if day.isoformat() < target.get("submitted_on", ""):
        raise ValueError("评审日期不能早于提交日期")
    if any(v["review"] is None for v in versions[:versions.index(target)]):
        raise ValueError("请先评审同轮较早的版本")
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
            update_card(folder)
            return target["review"]
        raise ValueError("该版本已复盘，历史记录已保留")
    quality = round(sum(scores[k] * w / 4 for k, w in WEIGHTS.items()))
    penalty = target["hints"] * 6 + (20 if target["consulted"] else 0)
    review.update(
        day=day.isoformat(),
        quality=quality,
        score=max(0, quality - penalty),
        solved=scores["correctness"] == 4 and target["status"] == "successful",
    )
    write(folder / target["name"] / "review.json", review)
    update_card(folder)
    return review


def current_session(sessions, pid, selector=None):
    matches = [s for s in sessions if s["problem"] == pid]
    if selector:
        matches = [s for s in matches if selector in (s["folder"].name, s["day"])]
        if len(matches) != 1:
            raise ValueError("找不到唯一的练习轮次，请用 --session r01 等轮次编号")
    if not matches:
        raise ValueError("请先 start 开始此题")
    return matches[-1]["folder"]
