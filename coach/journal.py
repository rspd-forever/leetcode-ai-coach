"""Numbered practice rounds, frozen attempts, and versions earned by passing tests."""

import json
import os
import re
import unicodedata
from codecs import BOM_UTF8
from contextlib import contextmanager
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile, TemporaryDirectory

from .catalog import CATALOG, url
from .scaffolds import scaffold
from .scoring import DRAFT_COMMENT, report_scores, validate_coaching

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
ROUNDS_START = "<!-- coach:rounds:start -->"
ROUNDS_END = "<!-- coach:rounds:end -->"
LEGACY_ROUND_INDEXES = ("STATUS.md", "SUBMISSIONS.md", "README.md")
SOURCE_ENCODING = re.compile(rb"^[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+")
SUBMISSION_COMMENT = re.compile(
    rb"^# Coach: Round (?:r\d+|\d{4}-\d{2}-\d{2}), (?:Version v\d+|Attempt a\d+(?:, Version v\d+)?)"
    rb"(?:; Submitted [^\r\n]+; Active \d+ min)?"
    rb"(?:; Status: (?:pending|successful|failed))?\r?\n"
)
SUBMISSION_LABELS = {"pending": "待测试", "successful": "提交成功", "failed": "失败记录"}
STATUS_ICONS = {"pending": "⏳", "successful": "✅", "failed": "❌"}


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
        moved.extend(update_card(folder))
        moved.extend(migrate_attempts(folder))
    return moved


def _safe_session_path(folder, path):
    root = Path(os.path.abspath(folder))
    target = Path(os.path.abspath(path))
    if root.is_symlink():
        raise ValueError(f"练习目录不能是符号链接：{root}")
    try:
        relative = target.relative_to(root)
    except ValueError as error:
        raise ValueError(f"路径超出练习目录：{path}") from error
    current = root
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise ValueError(f"无法操作符号链接：{current}")
    try:
        target.resolve().relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"路径超出练习目录：{path}") from error
    return target


def _validate_legacy_merge(source, target):
    if source.is_symlink() or target.is_symlink():
        raise ValueError(f"无法迁移符号链接：{source} 或 {target}")
    if not target.exists():
        return
    if source.is_dir() and target.is_dir():
        for child in source.iterdir():
            _validate_legacy_merge(child, target / child.name)
        return
    raise ValueError(f"无法迁移 {source}：{target} 已存在")


def _merge_legacy_tree(source, target):
    if source.is_dir() and target.is_dir():
        for child in sorted(source.iterdir()):
            _merge_legacy_tree(child, target / child.name)
        source.rmdir()
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    source.rename(target)


def migrate_attempts(folder):
    moved = []
    legacy = folder / "archive"
    attempts_dir = folder / "attempts"
    _safe_session_path(folder, legacy)
    _safe_session_path(folder, attempts_dir)
    if legacy.is_dir():
        if not attempts_dir.exists():
            legacy.rename(attempts_dir)
            moved.append((legacy, attempts_dir))
        else:
            children = sorted(legacy.iterdir())
            for old in children:
                _validate_legacy_merge(old, attempts_dir / old.name)
            for old in children:
                _merge_legacy_tree(old, attempts_dir / old.name)
            legacy.rmdir()
            moved.append((legacy, attempts_dir))
    attempts = load_session(folder)["versions"]
    next_number = next_version_number(attempts)
    renamed_legacy_attempts = False
    for attempt in attempts:
        old = folder / attempt["directory"]
        if old.parent != folder:
            continue
        target = attempts_dir / f"a{old.name[1:]}"
        old = _safe_session_path(folder, old)
        target = _safe_session_path(folder, target)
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
        target.parent.mkdir(exist_ok=True)
        old.rename(target)
        renamed_legacy_attempts = True
        old_report = target / "report.html"
        if old_report.is_file():
            content = old_report.read_text("utf-8")
            if '<h2 id="test-heading">测试结果</h2>' in content and '<h2 id="review-heading">详细评审</h2>' in content:
                old_report.unlink()
        moved.append((old, target))

    series_data = _read_series(folder)
    series_by_id = {item["id"]: item for item in series_data["series"]}
    move_plan = []
    for attempt in load_session(folder)["versions"]:
        series = series_by_id.get(attempt["series_id"])
        if not series:
            continue
        old = folder / attempt["directory"]
        target = attempts_dir / series["directory"] / attempt["name"]
        old = _safe_session_path(folder, old)
        target = _safe_session_path(folder, target)
        if old == target:
            continue
        if target.exists() or target.is_symlink():
            raise ValueError(f"无法迁移 {attempt['name']}：{target} 已存在")
        move_plan.append((old, target))

    for old, target in move_plan:
        target.parent.mkdir(parents=True, exist_ok=True)
        old.rename(target)
        if old.parent != attempts_dir and not any(old.parent.iterdir()):
            old.parent.rmdir()
        moved.append((old, target))

    series_path = folder / "series.json"
    series_updated = series_path.is_file() and read(series_path) != series_data
    if series_updated:
        write(series_path, series_data)
    if moved or series_updated:
        update_card(folder)
    if renamed_legacy_attempts:
        last = load_session(folder)["versions"][-1]
        work = folder / "work.py"
        if work.is_file():
            draft = work.read_bytes()
            header, body = _draft_parts(draft)
            if draft != header + body:
                _mark_draft(folder, work, draft, header, body, last)
    return moved


def _series_directory_name(series_id, title):
    normalized = (
        unicodedata.normalize("NFKD", title)
        .encode("ascii", "ignore")
        .decode("ascii")
        .casefold()
    )
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)[:80].strip("-")
    return f"{series_id}-{slug}" if slug else series_id


def _read_series(folder):
    path = folder / "series.json"
    if not path.exists():
        return {"schema": 2, "active": None, "series": []}
    data = read(path)
    items = data.get("series") if isinstance(data, dict) else None
    schema = data.get("schema") if isinstance(data, dict) else None
    if not isinstance(data, dict) or schema not in (1, 2) or not isinstance(items, list):
        raise ValueError(f"{path} 中的思路系列记录格式无效")
    ids = set()
    last_start = 0
    normalized_items = []
    for item in items:
        fields = {"id", "title", "starts_at"}
        if schema == 2:
            fields.add("directory")
        if (
            not isinstance(item, dict)
            or set(item) != fields
            or not isinstance(item["id"], str)
            or not re.fullmatch(r"s\d+", item["id"])
            or item["id"] in ids
            or not isinstance(item["title"], str)
            or not item["title"].strip()
            or "\n" in item["title"]
            or "\r" in item["title"]
            or not isinstance(item["starts_at"], str)
            or not re.fullmatch(r"a\d+", item["starts_at"])
        ):
            raise ValueError(f"{path} 中的思路系列记录格式无效")
        start = int(item["starts_at"][1:])
        if start <= last_start:
            raise ValueError(f"{path} 中的系列起始尝试必须递增")
        directory = (
            item.get("directory")
            if schema == 2
            else _series_directory_name(item["id"], item["title"])
        )
        if (
            not isinstance(directory, str)
            or not directory
            or directory in (".", "..")
            or "/" in directory
            or "\\" in directory
            or "\0" in directory
            or not (directory == item["id"] or directory.startswith(f"{item['id']}-"))
        ):
            raise ValueError(f"{path} 中的思路系列目录无效")
        directory = _series_directory_name(item["id"], item["title"])
        ids.add(item["id"])
        last_start = start
        normalized_items.append({**item, "directory": directory})
    if (
        not isinstance(data.get("active"), str)
        or data["active"] not in ids
        or not items
        or data["active"] != items[-1]["id"]
    ):
        raise ValueError(f"{path} 中的当前思路系列无效")
    return {"schema": 2, "active": data["active"], "series": normalized_items}


def _add_series(folder, title, start_at):
    title = title.strip() if isinstance(title, str) else ""
    if not title or "\n" in title or "\r" in title:
        raise ValueError("请提供一行非空的解题思路名称")
    session = load_session(folder)
    versions = session["versions"]
    existing = {attempt["name"] for attempt in versions}
    next_number = max((int(attempt["name"][1:]) for attempt in versions), default=0) + 1
    if start_at not in existing and start_at != f"a{next_number:02}":
        raise ValueError("系列起始点必须是现有尝试编号，如 a03")
    series_data = _read_series(folder)
    start_number = int(start_at[1:])
    if series_data["series"]:
        last = series_data["series"][-1]
        last_start = int(last["starts_at"][1:])
        if start_number == last_start:
            item = {
                **last,
                "title": title,
                "directory": _series_directory_name(last["id"], title),
            }
            series_data["series"][-1] = item
            series_data["active"] = item["id"]
            write(folder / "series.json", series_data)
            return item
        if start_number < last_start:
            raise ValueError("新系列必须从上一个系列开始位置之后的尝试开始")
    number = max((int(item["id"][1:]) for item in series_data["series"]), default=0) + 1
    series_id = f"s{number:02}"
    item = {
        "id": series_id,
        "title": title,
        "starts_at": start_at,
        "directory": _series_directory_name(series_id, title),
    }
    series_data["series"].append(item)
    series_data["active"] = item["id"]
    write(folder / "series.json", series_data)
    return item


def start_series(folder, title, start_at=None):
    migrate_attempts(folder)
    session = load_session(folder)
    attempts = session["versions"]
    if start_at is None:
        next_number = max((int(item["name"][1:]) for item in attempts), default=0) + 1
        start_at = f"a{next_number:02}"
    else:
        start_at = find_attempt(attempts, start_at)["name"]
    item = _add_series(folder, title, start_at)
    migrate_attempts(folder)
    update_card(folder)
    return item


def begin(folder, pid, day, mode, *, scaffolded=False):
    if not (folder / "start.json").exists():
        folder.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=folder.parent, prefix=".coach-tmp-") as staging:
            staged = Path(staging) / "session"
            write(staged / "start.json", {"problem": pid, "day": day.isoformat(), "mode": mode})
            write(staged / "work.py", DRAFT_COMMENT + "\n")
            write(staged / "approach.md", "")
            staged.rename(folder)
    draft = folder / "work.py"
    if scaffolded and draft.is_file() and not draft.is_symlink() and scaffold(pid):
        if draft.read_bytes().strip() in (b"", DRAFT_COMMENT.encode()):
            write(draft, scaffold(pid))
    update_card(folder)
    return draft


def load_session(folder, through=None):
    session = read(folder / "start.json")
    versions = []
    series_data = _read_series(folder)
    series_by_id = {item["id"]: item for item in series_data["series"]}
    attempts_folder = folder / "attempts"
    paths = [
        path
        for parent in (folder, attempts_folder, folder / "archive")
        for path in parent.glob("[av][0-9]*/submission.json")
    ]
    paths.extend(attempts_folder.glob("*/[av][0-9]*/submission.json"))
    paths.extend((folder / "archive").glob("*/[av][0-9]*/submission.json"))
    paths = [path for path in paths if re.fullmatch(r"[av]\d+", path.parent.name)]
    if len({int(path.parent.name[1:]) for path in paths}) != len(paths):
        raise ValueError(f"{folder} 中有重复的尝试编号")
    for path in sorted(paths, key=lambda p: int(p.parent.name[1:])):
        attempt_folder = path.parent
        v = read(path)
        v["name"] = attempt_folder.name
        v["directory"] = attempt_folder.relative_to(folder)
        if through and v.get("submitted_on", session["day"]) > through:
            continue
        attempt_number = int(attempt_folder.name[1:])
        assigned = next(
            (
                item for item in reversed(series_data["series"])
                if attempt_number >= int(item["starts_at"][1:])
            ),
            None,
        )
        series_id = assigned["id"] if assigned else v.get("series_id")
        series = series_by_id.get(series_id)
        v["series_id"] = series_id
        v["series_title"] = (
            series["title"] if series else
            f"系列 {series_id}" if series_id else "未归类的旧尝试"
        )
        results = attempt_folder / "test-results.json"
        runs = read(results)["runs"] if results.exists() else []
        if through:
            runs = [run for run in runs if run["day"] <= through]
        v["status"] = test_status(runs[-1]) if runs else "pending"
        v["latest_run"] = runs[-1] if runs else None
        benchmark_path = attempt_folder / "benchmark.json"
        v["benchmark"] = read(benchmark_path) if benchmark_path.exists() else None
        v["version"] = next((run["version"] for run in runs if "version" in run), None)
        review_path = attempt_folder / "review.json"
        v["review"] = read(review_path) if review_path.exists() else None
        if through and v["review"] and v["review"]["day"] > through:
            v["review"] = None
        if v["review"]:
            if "rubric" in v["review"]:
                snapshot = attempt_folder / "solution.py"
                lines = snapshot.read_text("utf-8-sig", errors="replace").splitlines() if snapshot.is_file() else []
                v["review"]["report_scores"] = report_scores(
                    v["review"]["rubric"], v, lines,
                    levels=v["review"]["scores"] if "coaching" in v["review"] else None,
                )
            v["review"]["solved"] = (
                v["status"] == "successful" and v["review"]["scores"]["correctness"] == 4
            )
        versions.append(v)
    # A hint after the most recent submission leaves an open optimization task.
    hint_count = sum(event["kind"] == "hint" for event in assistance(folder))
    closed = folder / "follow-up.json"
    resolved = read(closed) if closed.exists() else {}
    session["follow_up"] = bool(
        versions and versions[-1]["review"] and versions[-1]["review"]["solved"]
        and hint_count > versions[-1]["hints"]
        and resolved != {"attempt": versions[-1]["name"], "hints": hint_count}
    )
    session.update(
        versions=versions, folder=folder, series=series_data["series"],
        active_series=series_data["active"],
    )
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


def series_label(series_id, title):
    if not series_id:
        return "未归类的旧尝试"
    title = re.sub(
        r"([\\`*_{}\[\]()#+.!|>])", r"\\\1", title.replace("\n", " ").replace("\r", " ")
    )
    return f"思路系列 {series_id} · {title}"


def group_attempts(attempts):
    groups = {}
    for attempt in reversed(attempts):
        key = attempt.get("series_id")
        if key not in groups:
            groups[key] = {
                "id": key,
                "title": attempt["series_title"],
                "attempts": [],
            }
        groups[key]["attempts"].append(attempt)
    return list(groups.values())


def round_title(name):
    number = name.removeprefix("r")
    return f"Round {int(number)}" if name.startswith("r") and number.isdecimal() else name


def test_summary(attempt):
    run = attempt["latest_run"]
    if run is None:
        return "待测试"
    total = len(run["cases"])
    parts = [f"{run['passed']}/{total} 通过" if total else "未执行用例"]
    parts.extend(
        f"{run[key]} {label}" for key, label in (
            ("failed", "失败"), ("errors", "错误"), ("skipped", "跳过"),
        ) if run[key]
    )
    return " · ".join(parts)


def record_test_run(folder, version, result, day):
    versions = load_session(folder)["versions"]
    attempt = find_attempt(versions, version)
    version = attempt["name"]
    path = folder / attempt["directory"] / "test-results.json"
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


def difficulty_label(difficulty):
    icon = {"Easy": "🟢", "Medium": "🟠", "Hard": "🔴"}[difficulty]
    return f"{icon} {difficulty}"


def _problem_heading(pid):
    problem = CATALOG[pid]
    return f"# LeetCode #{pid} · {problem['title']} · {problem['title_zh']}"


def _upgrade_heading(content, pid):
    old = f"# LeetCode #{pid} · {CATALOG[pid]['title']}\n"
    if content.startswith(old):
        return _problem_heading(pid) + "\n" + content[len(old):]
    return content


def _problem_intro(pid):
    problem = CATALOG[pid]
    return (
        f"{_problem_heading(pid)}\n\n"
        f"**{difficulty_label(problem['difficulty'])}** · {problem['topic']} · "
        f"[官方题目 ↗]({url(problem)})\n\n"
        f"> **题目约束**　{problem['constraints']}\n"
    )


def _legacy_intro(pid):
    problem = CATALOG[pid]
    return (
        f"{_problem_heading(pid)}\n\n"
        f"- 官方题目：[打开 LeetCode #{pid}]({url(problem)})\n"
        f"- 难度：{problem['difficulty']}\n"
        f"- 方向：{problem['topic']}\n"
        f"- 约束：{problem['constraints']}\n"
    )


def _update_section(path, content, start, end, body):
    section = f"{start}\n{body}\n{end}"
    if start in content and end in content:
        before, _, rest = content.partition(start)
        _, _, after = rest.partition(end)
        content = before + section + after
    else:
        content = content.rstrip() + "\n\n" + section + "\n"
    if not path.exists() or content != path.read_text("utf-8"):
        write(path, content)


def _update_problem_index(folder, pid):
    from .attempt_report import complexity_label

    path = folder / "README.md"
    content = path.read_text("utf-8") if path.exists() else _problem_intro(pid)
    content = _upgrade_heading(content, pid)
    legacy = _legacy_intro(pid)
    if content.startswith(legacy):
        content = _problem_intro(pid) + content[len(legacy):]
    rows = ["## 📊 练习结果", ""]
    rounds = [(read(start)["day"], start.parent) for start in folder.glob("*/start.json")]
    ordered = sorted(
        rounds,
        key=lambda item: (item[0], int(item[1].name[1:]) if item[1].name.startswith("r") else 0),
        reverse=True,
    )
    for number, (_, round_folder) in enumerate(ordered):
        name = round_folder.name
        action = "继续作答" if number == 0 else "作答"
        links = [f"[{action}]({name}/work.py)", f"[思路]({name}/approach.md)"]
        if (round_folder / "notes.md").is_file():
            links.append(f"[笔记]({name}/notes.md)")
        session = load_session(round_folder)
        attempts = session["versions"]
        mode = "模拟面试" if session["mode"] == "mock" else "普通练习"
        has_report = (round_folder / "report.md").is_file()
        if attempts and has_report:
            links.append(f"[详细评审]({name}/report.md)")
        rows.extend([
            f"### {round_title(name)}", "",
            f"开始于 {session['day']} · {mode}　｜　" + " · ".join(links), "",
        ])
        if not attempts:
            rows.extend(["本轮尚未保存提交。", ""])
            continue
        legacy_scores = []
        for group in group_attempts(attempts):
            rows.extend([
                f"#### {series_label(group['id'], group['title'])} · "
                f"{len(group['attempts'])} 次尝试", "",
                "|尝试|提交日期|累计用时|状态|最近测试|测试日期|时间复杂度|额外空间|🔵 答案质量|🟣 面试表现|",
                "|---|---|---:|---|---|---|---|---|---:|---:|",
            ])
            for attempt in group["attempts"]:
                label = attempt_label(attempt)
                if has_report:
                    label = f"[{label}]({name}/report.md#{attempt['name']})"
                review = attempt["review"]
                if not review:
                    solution = interview = "待评审"
                elif rating := review.get("report_scores"):
                    solution = f"**{rating['solution']}/100**"
                    interview = f"**{rating['interview']}/100**"
                else:
                    solution = interview = "—"
                    legacy_scores.append(f"{attempt['name']} {review['score']}/100")
                time = complexity_label(attempt["review"], "time_complexity")
                space = complexity_label(attempt["review"], "space_complexity")
                status = attempt["status"]
                run = attempt["latest_run"]
                tests = test_summary(attempt) if run is not None else "—"
                tested_on = run["day"] if run is not None else "—"
                rows.append(
                    f"|{label}|{attempt.get('submitted_on', '提交日期未记录')}|"
                    f"{attempt['minutes']} 分钟|{STATUS_ICONS[status]} {SUBMISSION_LABELS[status]}|"
                    f"{tests}|{tested_on}|{time}|{space}|{solution}|{interview}|"
                )
            rows.append("")
        rows.extend([
            "🔵 **答案质量**只看代码。🟣 **面试表现**综合答案质量、独立性、表达、自主测试和时间管理。", "",
        ])
        if legacy_scores:
            rows.extend(["原评分（未分项）　" + " · ".join(legacy_scores), ""])
    _update_section(path, content, ROUNDS_START, ROUNDS_END, "\n".join(rows).rstrip())


def _legacy_card_notes(content, pid):
    intro = _problem_intro(pid)
    content = _upgrade_heading(content, pid)
    legacy = _legacy_intro(pid)
    for prefix in (intro, legacy, legacy.replace("https://leetcode.com/", "https://leetcode.cn/")):
        if content.startswith(prefix):
            links = "- 作答：[work.py](work.py) · 思路：[approach.md](approach.md)\n"
            content = content.removeprefix(prefix).removeprefix(links)
            break
    else:
        content = re.sub(
            r"^# (?:r\d+|\d{4}-\d{2}-\d{2}) · (?:练习状态|提交与评审)\n",
            "",
            content,
        )
        links = "[题目首页](../README.md) · [作答](work.py) · [思路](approach.md)\n"
        content = content.lstrip("\n").removeprefix(links)
    before, start, rest = content.partition(RESULTS_START)
    _, end, after = rest.partition(RESULTS_END)
    if start and end:
        content = before + after
    return content.strip("\n")


def _save_legacy_card_notes(folder, pid):
    notes = folder / "notes.md"
    existing = notes.read_text("utf-8") if notes.is_file() else ""
    content = existing
    retired = []
    for name in LEGACY_ROUND_INDEXES:
        old = folder / name
        if not old.is_file():
            continue
        custom = _legacy_card_notes(old.read_text("utf-8"), pid)
        if custom.strip():
            entry = f"<!-- coach:migrated:{name} -->\n\n{custom}\n"
            if entry not in content:
                content = content.rstrip("\n") + "\n\n" + entry if content else entry
            retired.append((old, notes))
        else:
            retired.append((old, folder.parent / "README.md"))
    if content != existing:
        write(notes, content)
    return retired


def update_card(folder):
    from .attempt_report import remove_legacy_report, render_round

    session = load_session(folder)
    if session["versions"]:
        render_round(folder, session)
    retired = _save_legacy_card_notes(folder, session["problem"])
    _update_problem_index(folder.parent, session["problem"])
    if session["versions"]:
        remove_legacy_report(folder)
    for old, _ in retired:
        old.unlink()
    return retired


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
    _safe_session_path(folder, folder)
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
    if code.strip() == scaffold(read(folder / "start.json")["problem"]).encode().strip():
        raise ValueError("当前仍为空白框架，请先留下自己的尝试")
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
        previous = folder / last["directory"]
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
    series_data = _read_series(folder)
    if series_data["active"] is None:
        title = "初始思路" if not versions else "当前思路"
        _add_series(folder, title, name)
        series_data = _read_series(folder)
    metadata = {
        "name": name,
        "submitted_on": submitted_on,
        "minutes": minutes,
        "hints": sum(e["kind"] == "hint" for e in events),
        "independent": not events and not versions,
        "consulted": any(e["kind"] == "reference" for e in events),
        "series_id": series_data["active"],
    }
    if submitted_at is not None and submitted_at.date() == day:
        metadata["submitted_at"] = submitted_at.isoformat(timespec="seconds")
    with TemporaryDirectory(dir=folder, prefix=".coach-tmp-") as staging:
        staged = Path(staging) / name
        staged.mkdir()
        (staged / "solution.py").write_bytes(code)
        (staged / "approach.md").write_bytes(notes)
        write(staged / "submission.json", metadata)
        active_series = next(
            item for item in series_data["series"] if item["id"] == series_data["active"]
        )
        target = folder / "attempts" / active_series["directory"] / name
        target = _safe_session_path(folder, target)
        target.parent.mkdir(parents=True, exist_ok=True)
        staged.rename(target)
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
    if "rubric" in feedback:
        report_scores(feedback["rubric"], target)
        review["rubric"] = feedback["rubric"]
    if "coaching" in feedback:
        if "rubric" not in feedback:
            raise ValueError("新版评审需要 rubric")
        validate_coaching(feedback, target)
        review["coaching"] = feedback["coaching"]
    if saved := target["review"]:
        if "coaching" in review and "coaching" not in saved:
            raise ValueError("历史评审保留原评分版本，请在新尝试使用新版评审")
        if any(saved[k] != v for k, v in review.items() if k in saved):
            raise ValueError("该版本已复盘，历史记录已保留")
        if "rubric" in review and "rubric" not in saved:
            path = folder / target["directory"] / "review.json"
            write(path, {**read(path), "rubric": review["rubric"]})
        update_card(folder)
        return find_attempt(load_session(folder)["versions"], version)["review"]
    quality = round(sum(scores[k] * w / 4 for k, w in WEIGHTS.items()))
    penalty = target["hints"] * 6 + (20 if target["consulted"] else 0)
    review.update(
        day=day.isoformat(),
        quality=quality,
        score=max(0, quality - penalty),
        solved=scores["correctness"] == 4 and target["status"] == "successful",
    )
    write(folder / target["directory"] / "review.json", review)
    update_card(folder)
    return find_attempt(load_session(folder)["versions"], version)["review"]


def current_session(sessions, pid, selector=None):
    matches = [s for s in sessions if s["problem"] == pid]
    if selector:
        matches = [s for s in matches if selector in (s["folder"].name, s["day"])]
        if len(matches) != 1:
            raise ValueError("找不到唯一的练习轮次，请用 --session r01 等轮次编号")
    if not matches:
        raise ValueError("请先 start 开始此题")
    return matches[-1]["folder"]
