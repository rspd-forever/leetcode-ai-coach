"""Render one offline scorecard per round, with earlier attempts folded."""

from html import escape
from string import Template
from urllib.parse import quote

from .catalog import CATALOG, DATA

OUTCOMES = {"passed": "通过", "failed": "失败", "error": "错误", "skipped": "跳过"}
SCORES = {
    "correctness": "正确性",
    "efficiency": "效率",
    "python": "Python",
    "communication": "沟通",
    "testing": "测试",
}
FEEDBACK = {
    "strength": "做得好的地方",
    "mistake": "问题与反例",
    "next_change": "下一步",
    "time_complexity": "时间复杂度",
    "space_complexity": "空间复杂度",
    "evidence": "评分与测试证据",
    "python_lesson": "Python 笔记",
    "comparison": "参考与取舍",
}


def _test_section(runs):
    if not runs:
        return '<p class="muted">这次尝试还没有测试记录。</p>'

    latest = runs[-1]
    counts = "".join(
        f'<div class="count {kind if latest[key] else "neutral"}">'
        f'<strong>{latest[key]}</strong>{label}</div>'
        for key, kind, label in (
            ("passed", "passed", "通过"), ("failed", "failed", "失败"),
            ("errors", "error", "错误"), ("skipped", "skipped", "跳过"),
        )
    )
    sections = [f'<div class="counts" aria-label="最近一次测试统计">{counts}</div>']
    for number, run in reversed(list(enumerate(runs, 1))):
        opened = " open" if number == len(runs) else ""
        sections.append(f'<details class="run"{opened}><summary>第 {number} 次 · {escape(run["day"])}'
                        f' · {run["passed"]} 通过 · {run["failed"]} 失败'
                        f' · {run["errors"]} 错误 · {run["skipped"]} 跳过</summary>')
        sections.append(f'<p class="command"><code>{escape(run["command"])}</code></p>')
        if run["cases"]:
            sections.append('<table><thead><tr><th scope="col">用例</th><th scope="col">结果</th>'
                            '<th scope="col">耗时</th></tr></thead><tbody>')
            for case in run["cases"]:
                kind = case["outcome"]
                label = OUTCOMES.get(kind, "未知")
                css_class = kind if kind in OUTCOMES else "neutral"
                sections.append(
                    f'<tr><td><code>{escape(case["name"])}</code></td>'
                    f'<td><span class="badge {css_class}">{label}</span></td>'
                    f'<td>{case["duration_seconds"]:.3f} 秒</td></tr>'
                )
            sections.append("</tbody></table>")
            for case in run["cases"]:
                if case["detail"]:
                    sections.append(f'<div class="failure"><h3>{escape(case["name"])}</h3>'
                                    f'<pre>{escape(case["detail"])}</pre></div>')
        elif run.get("output"):
            sections.append(f'<div class="failure"><pre>{escape(run["output"])}</pre></div>')
        sections.append("</details>")
    return "\n".join(sections)


def _review_section(review):
    if not review:
        return '<p class="muted">等待教练评审。</p>'

    scores = "".join(
        f'<div><dt>{label}</dt><dd>{review["scores"][key]} / 4</dd></div>'
        for key, label in SCORES.items()
    )
    notes = "".join(
        f'<div class="{key}"><dt>{label}</dt><dd>{escape(review[key])}</dd></div>'
        for key, label in FEEDBACK.items()
    )
    return f'<dl class="rubric" aria-label="五项评分">{scores}</dl><dl class="feedback">{notes}</dl>'


def _attempt_content(folder, attempt):
    from .journal import read

    path = folder / attempt["directory"]
    results = path / "test-results.json"
    runs = read(results)["runs"] if results.is_file() else []
    review = attempt["review"]
    grade = (f'<strong>{review["score"]}<small> / 100</small></strong>'
             f'<small>作品质量 {review["quality"]} / 100</small>' if review else '<small>待评审</small>')
    files = [("solution.py", "代码快照"), ("approach.md", "提交时的思路")]
    files.extend((item.name, item.name) for item in sorted(path.glob("test_*.py")))
    if runs:
        files.append(("test-results.json", "测试原始记录"))
    links = "".join(
        f'<a href="{quote((attempt["directory"] / name).as_posix())}">{escape(label)}</a>'
        for name, label in files
    )
    submitted = attempt.get("submitted_at", attempt.get("submitted_on", "提交时间未记录"))
    return grade, links, escape(submitted.replace("T", " ", 1)), _test_section(runs), _review_section(review)


def render_round(folder, session):
    from .journal import SUBMISSION_LABELS, attempt_label, round_title, test_summary, write

    attempt = session["versions"][-1]
    grade, links, submitted, tests, review = _attempt_content(folder, attempt)
    timeline = []
    for item in reversed(session["versions"]):
        score = f"{item['review']['score']}/100" if item["review"] else "—"
        status = item["status"]
        summary = "—" if status == "pending" else escape(test_summary(item))
        timeline.append(
            f'<li><a href="#{item["name"]}">{escape(attempt_label(item))}</a>'
            f'<span class="badge {status}">{SUBMISSION_LABELS[status]}</span>'
            f'<span>{summary}</span><span class="score">{score}</span></li>'
        )
    overview = (
        f'<nav class="card timeline" aria-label="本轮各次尝试"><h2>尝试一览</h2>'
        f'<ul>{"".join(timeline)}</ul></nav>'
    ) if len(timeline) > 1 else ""
    history = []
    for previous in reversed(session["versions"][:-1]):
        _, old_links, old_date, old_tests, old_review = _attempt_content(folder, previous)
        label = escape(attempt_label(previous))
        status = previous["status"]
        score = f"{previous['review']['score']}/100" if previous["review"] else "待评审"
        history.append(
            f'<details class="past" id="{previous["name"]}"><summary>{label} · {old_date} · '
            f'<span class="badge {status}">{SUBMISSION_LABELS[status]}</span> · {score}</summary>'
            f'<div class="links">{old_links}</div>'
            f'<h3>测试结果</h3>{old_tests}<h3>详细评审</h3>{old_review}</details>'
        )
    folded = f'<section class="card"><h2>历史尝试</h2>{"".join(history)}</section>' if history else ""
    problem_id = session["problem"]
    round_name = round_title(folder.name)
    content = Template((DATA / "attempt.html").read_text("utf-8")).substitute(
        title=escape(CATALOG[problem_id]["title"]), problem=problem_id, round=escape(round_name),
        difficulty=escape(CATALOG[problem_id]["difficulty"]),
        round_anchor=escape(round_name.lower().replace(" ", "-")),
        attempt=escape(attempt_label(attempt)), status=attempt["status"],
        status_label=SUBMISSION_LABELS[attempt["status"]], submitted=submitted,
        minutes=attempt["minutes"], links=links, grade=grade, anchor=attempt["name"],
        tests=tests, review=review, history=folded, overview=overview,
    )
    output = folder / "report.html"
    if not output.exists() or output.read_text("utf-8") != content:
        write(output, content)
