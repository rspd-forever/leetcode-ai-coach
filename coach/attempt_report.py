"""Render a Markdown report with stable headings for each attempt."""

import re
from html import escape
from urllib.parse import quote

from .catalog import CATALOG

OUTCOMES = {"passed": "✅ 通过", "failed": "❌ 失败", "error": "❗ 错误", "skipped": "跳过"}
SCORES = {
    "correctness": "正确性",
    "efficiency": "效率",
    "python": "Python",
    "communication": "沟通",
    "testing": "测试",
}


def _callout(kind, title, text):
    body = escape(text, quote=False).replace("\n", "\n> ")
    return [f"> [!{kind}]", f"> **{title}**　{body}", ""]


def _cell(value):
    return escape(value, quote=False).replace("|", "&#124;").replace("\n", "<br>")


def complexity_label(review, field):
    if not review:
        return "待评审"
    text = review[field]
    bounds = re.findall(r"[OΘΩ] *\((?:[^()]|\([^()]*\))*\)", text)
    distinct = list(dict.fromkeys(bounds))
    label = distinct[0] if len(distinct) == 1 else text
    return _cell(label.replace("^2)", "²)"))


def _case_label(name, labels):
    parameter = re.search(r"\[(.+)\]$", name)
    key = parameter.group(1) if parameter else name.removeprefix("test_")
    label = labels.get(key, key.replace("_", " ").replace("-", " "))
    return _cell(label if len(label) <= 20 else label[:19] + "…")


def _test_run(run, labels, *, collapse_cases=False):
    cases = run["cases"]
    lines = []
    fields = ("input", "expected", "actual")
    show_values = any(key in case for case in cases for key in fields)
    columns = ["用例"]
    if show_values:
        columns.extend(["输入", "预期返回值", "你的返回值"])
    columns.extend(["耗时", "结果"])
    if cases:
        lines.extend(["|" + "|".join(columns) + "|", "|---" * len(columns) + "|"])
    failures = []
    for case in cases:
        identifier = _case_label(case["name"], labels)
        outcome = OUTCOMES.get(case["outcome"], "未知")
        cells = [identifier]
        if show_values:
            cells.extend(_cell(case.get(key, "未记录")) for key in fields)
        cells.extend([f'{case["duration_seconds"]:.3f} s', outcome])
        lines.append("|" + "|".join(cells) + "|")
        if case["detail"]:
            failures.append(f'- **{outcome}**　{identifier} — {_cell(case["detail"])}')
    if not cases and run.get("output"):
        lines.extend(["<pre>" + escape(run["output"]) + "</pre>"])
    lines.extend(["", "运行命令　<code>" + escape(run["command"]) + "</code>", ""])
    if cases and collapse_cases:
        lines = [
            f"<details><summary>查看全部 {len(cases)} 个测试用例</summary>", "",
            *lines, "</details>", "",
        ]
    if failures:
        lines.extend(["> [!WARNING]", "> **未通过的用例**", ">"])
        lines.extend(f"> {failure}" for failure in failures)
        lines.append("")
    return lines


def _tests(runs, labels):
    from .journal import STATUS_ICONS, test_status, test_summary

    if not runs:
        return ["这次尝试还没有测试记录。", ""]
    lines = []
    for number, run in reversed(list(enumerate(runs, 1))):
        summary = test_summary({"latest_run": run})
        title = f'第 {number} 次测试 · {run["day"]} · {summary}'
        if number == len(runs):
            icon = STATUS_ICONS[test_status(run)]
            lines.extend([f"### {icon} {title}", "", *_test_run(run, labels, collapse_cases=True)])
        else:
            lines.extend([f"<details><summary>{title}</summary>", "", *_test_run(run, labels), "</details>", ""])
    return lines


def _review(review):
    if not review:
        return ["等待教练评审。", ""]
    colors = ("🔴", "🔴", "🟠", "🔵", "🟢")
    scores = [review["scores"][key] for key in SCORES]
    lines = [
        f'### 📊 教练评审 · {review["score"]}/100 · {review["day"]}', "",
        "|" + "|".join(SCORES.values()) + "|",
        "|:---:" * len(SCORES) + "|",
        "|" + "|".join(f"{colors[score]} **{score}/4**" for score in scores) + "|", "",
    ]
    if review["quality"] != review["score"]:
        lines.extend([f'辅助扣分前的质量分为 {review["quality"]}/100。', ""])
    lines.extend([
        "#### 代码点评", "",
        f'**🟢 做得好的地方**　{escape(review["strength"], quote=False)}', "",
        f'**🟠 问题与反例**　{escape(review["mistake"], quote=False)}', "",
        *_callout("TIP", "下一步", review["next_change"]),
        "#### 复杂度与取舍", "",
        f'**时间复杂度**　{escape(review["time_complexity"], quote=False)}', "",
        f'**空间复杂度**　{escape(review["space_complexity"], quote=False)}', "",
        f'**参考与取舍**　{escape(review["comparison"], quote=False)}', "",
        *_callout("NOTE", "Python 笔记", review["python_lesson"]),
        "<details><summary>评审时的测试与评分依据</summary>", "",
        escape(review["evidence"], quote=False), "", "</details>", "",
    ])
    return lines


def _attempt(folder, attempt):
    from .journal import STATUS_ICONS, read, test_summary

    path = folder / attempt["directory"]
    results = path / "test-results.json"
    data = read(results) if results.is_file() else {}
    runs = data.get("runs", [])
    files = [("solution.py", "代码快照"), ("approach.md", "提交时的思路")]
    files.extend((item.name, item.name) for item in sorted(path.glob("test_*.py")))
    if runs:
        files.append(("test-results.json", "测试原始记录"))
    links = " · ".join(
        f'[{label}]({quote((attempt["directory"] / name).as_posix())})'
        for name, label in files if (path / name).is_file()
    )
    submitted = attempt.get("submitted_at", attempt.get("submitted_on", "提交日期未记录"))
    icon = STATUS_ICONS[attempt["status"]]
    score = f'{attempt["review"]["score"]}/100' if attempt["review"] else "待评审"
    return [
        f'## {attempt["name"]}', "",
        f"<details><summary>{icon} {test_summary(attempt)} · {score} · 测试与评审</summary>", "",
        f'{submitted.replace("T", " ", 1)} · 累计 {attempt["minutes"]} 分钟 · {attempt["hints"]} 次提示', "",
        links, "", *_tests(runs, data.get("case_labels", {})), *_review(attempt["review"]),
        "</details>", "",
    ]


def render_round(folder, session):
    from .journal import attempt_label, difficulty_label, round_title, write

    pid = session["problem"]
    problem = CATALOG[pid]
    title = round_title(folder.name)
    anchor = title.lower().replace(" ", "-")
    links = [f"[返回本轮总览](../README.md#{anchor})"]
    attempts = list(reversed(session["versions"]))
    links.extend(f'[{attempt_label(item)}](#{item["name"]})' for item in attempts)
    lines = [
        f'# LeetCode #{pid} · {problem["title"]} · {title}', "",
        f'**{difficulty_label(problem["difficulty"])}** · {problem["topic"]}', "",
        " · ".join(links), "",
    ]
    for attempt in attempts:
        lines.extend(["---", ""])
        lines.extend(_attempt(folder, attempt))
    content = "\n".join(lines)
    output = folder / "report.md"
    if not output.exists() or output.read_text("utf-8") != content:
        write(output, content)


def remove_legacy_report(folder):
    legacy = folder / "report.html"
    if legacy.is_file():
        html = legacy.read_text("utf-8")
        generated = 'class="hero"' in html or '<article id="a' in html or '<article id="v' in html
        if html.startswith("<!doctype html>") and 'href="../README.md' in html and generated:
            legacy.unlink()
