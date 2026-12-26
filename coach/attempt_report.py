"""Render a Markdown report with stable headings for each attempt."""

import re
from html import escape
from urllib.parse import quote

from .catalog import CATALOG
from .scoring import COACHING, INTERVIEW, SOLUTION, score_label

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
    label = f"💡 {title}" if kind == "TIP" else title
    if kind == "TIP":
        return [f"> **{label}**　{body}", ""]
    return [f"> [!{kind}]", f"> **{label}**　{body}", ""]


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


def _score_panel(attempt):
    from .journal import STATUS_ICONS, test_summary

    review = attempt["review"]
    rating = review["report_scores"]
    rubric = review["rubric"]
    points = rating["points"]
    core = sum(points[k] for k in ("correctness", "time", "space"))
    lines = [
        "| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |",
        "|:---:|:---:|:---:|",
        f'| **{rating["solution"]} / 100** | **{rating["interview"]} / 100** '
        f'| {STATUS_ICONS[attempt["status"]]} **{test_summary(attempt)}** |', "",
        f'**算法 {core}/80**　正确性 {points["correctness"]}/40 · 时间 {points["time"]}/25 · 空间 {points["space"]}/15', "",
        f'**实现 {points["clarity"] + points["style"]}/20**　代码质量 {points["clarity"]}/10 · Python 风格 {points["style"]}/10', "",
    ]
    if rating["deductions"]:
        lines.extend([
            f'#### 🟠 答案扣分明细 · 共 {100 - rating["solution"]} 分', "",
            "|位置|维度|原因与建议|扣分|", "|---|---|---|---:|",
        ])
        for item in rating["deductions"]:
            source = quote((attempt["directory"] / "solution.py").as_posix())
            line = item.get("line")
            link = f"[L{line}]({source}#L{line})" if line else "整体"
            label = SOLUTION[item["category"]][0]
            lines.append(f'|{link}|{label}|{_cell(item["reason"])}|**−{item["points"]}**|')
        lines.append("")
    help_used = "查阅参考" if attempt["consulted"] else f'{attempt["hints"]} 次提示'
    if "coaching" in review and attempt["name"] != "a01":
        help_used += " · 同轮改稿，独立性最高 10 分"
    lines.extend([
        f'<details><summary>🟣 面试分怎么算 · {rating["raw"]:g} 分（四舍五入为 {rating["interview"]} 分）</summary>', "",
        "|维度|得分|依据|", "|---|---:|---|",
        f'|答案质量|{rating["solution"] / 2:g}/50|答案分 × 50%|',
        f'|独立性|{rating["independence"]}/20|{help_used}，辅助只在本项计入|',
    ])
    for key, (label, limit) in INTERVIEW.items():
        item = rubric[key]
        lines.append(f'|{label}|{item["points"]}/{limit}|{_cell(item["reason"])}|')
    lines.extend(["", "</details>", ""])
    return lines


def _review(review):
    if not review:
        return ["等待教练评审。", ""]
    colors = ("🔴", "🔴", "🟠", "🔵", "🟢")
    scores = [review["scores"][key] for key in SCORES]
    lines = [
        f'### 📊 复习基准 · {review["score"]}/100 · {review["day"]}', "",
        "|" + "|".join(SCORES.values()) + "|",
        "|:---:" * len(SCORES) + "|",
        "|" + "|".join(f"{colors[score]} **{score}/4**" for score in scores) + "|", "",
    ]
    if review["quality"] != review["score"]:
        lines.extend([f'辅助扣分前的质量分为 {review["quality"]}/100。', ""])
    if "report_scores" in review:
        lines = ["<details><summary>复习基准 · 用于安排间隔</summary>", "", *lines, "</details>", ""]
    lines.extend([
        "#### 代码点评", "",
        f'**🟢 做得好的地方**　{escape(review["strength"], quote=False)}', "",
        f'**🟠 问题与反例**　{escape(review["mistake"], quote=False)}', "",
        *_callout("TIP", "下一步", review["next_change"]),
        *[
            f'**{label}**　{escape(review["coaching"][key], quote=False)}\n'
            for key, label in COACHING.items() if "coaching" in review
        ],
        "#### 复杂度与取舍", "",
        f'**时间复杂度**　{escape(review["time_complexity"], quote=False)}', "",
        f'**空间复杂度**　{escape(review["space_complexity"], quote=False)}', "",
        f'**参考与取舍**　{escape(review["comparison"], quote=False)}', "",
        *_callout("NOTE", "Python 笔记", review["python_lesson"]),
        "<details><summary>评审时的测试与评分依据</summary>", "",
        escape(review["evidence"], quote=False), "", "</details>", "",
    ])
    return lines


def _attempt(folder, attempt, *, latest):
    from .journal import STATUS_ICONS, read, test_summary

    path = folder / attempt["directory"]
    results = path / "test-results.json"
    data = read(results) if results.is_file() else {}
    benchmark = read(path / "benchmark.json") if (path / "benchmark.json").is_file() else None
    runs = data.get("runs", [])
    files = [("solution.py", "代码快照"), ("approach.md", "提交时的思路")]
    files.extend((item.name, item.name) for item in sorted(path.glob("test_*.py")))
    if runs:
        files.append(("test-results.json", "测试原始记录"))
    if benchmark:
        files.append(("benchmark.json", "基准原始记录"))
    links = " · ".join(
        f'[{label}]({quote((attempt["directory"] / name).as_posix())})'
        for name, label in files if (path / name).is_file()
    )
    submitted = attempt.get("submitted_at", attempt.get("submitted_on", "提交日期未记录"))
    icon = STATUS_ICONS[attempt["status"]]
    score = score_label(attempt["review"]) if attempt["review"] else "待评审"
    panel = _score_panel(attempt) if (attempt["review"] or {}).get("report_scores") else []
    return [
        f'### {attempt["name"]}', "",
        *(panel if latest else []),
        f"<details><summary>{icon} {test_summary(attempt)} · {score} · 测试与评审</summary>", "",
        f'{submitted.replace("T", " ", 1)} · 累计 {attempt["minutes"]} 分钟 · {attempt["hints"]} 次提示', "",
        links, "",
        *([] if latest else panel),
        *_tests(runs, data.get("case_labels", {})),
        *(_benchmark_section(benchmark) if benchmark else []),
        *_review(attempt["review"]),
        "</details>", "",
    ]


def _benchmark_section(benchmark):
    lines = ["#### 本地性能基准", "", "> 仅用于同一机器上的提交对比，不代表 LeetCode 全站分布。", "",
             "|规模|重复|中位数 ms|平均 ms|标准差 ms|峰值内存 MB|", "|---:|---:|---:|---:|---:|---:|"]
    for case in benchmark.get("cases", []):
        timing = case.get("time_ms", {})
        memory = case.get("memory_mb", {})
        lines.append(
            f'|{_cell(str(case.get("size", "—")))}|{case.get("repeats", "—")}|'
            f'{timing.get("median", "—")}|{timing.get("mean", "—")}|'
            f'{timing.get("stdev", "—")}|{memory.get("peak", "—")}|'
        )
    lines.append("")
    return lines


def render_round(folder, session):
    from .journal import (
        attempt_label,
        difficulty_label,
        group_attempts,
        round_title,
        series_label,
        write,
    )

    pid = session["problem"]
    problem = CATALOG[pid]
    title = round_title(folder.name)
    anchor = title.lower().replace(" ", "-")
    links = [f"[返回本轮总览](../README.md#{anchor})"]
    groups = group_attempts(session["versions"])
    attempts = [attempt for group in groups for attempt in group["attempts"]]
    links.extend(f'[{attempt_label(item)}](#{item["name"]})' for item in attempts)
    lines = [
        f'# LeetCode #{pid} · {problem["title"]} · {title}', "",
        f'**{difficulty_label(problem["difficulty"])}** · {problem["topic"]}', "",
        " · ".join(links), "",
    ]
    for group in groups:
        lines.extend(["---", ""])
        lines.extend([f"## {series_label(group['id'], group['title'])}", ""])
        for attempt in group["attempts"]:
            lines.extend(
                _attempt(folder, attempt, latest=attempt["name"] == attempts[0]["name"])
            )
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
