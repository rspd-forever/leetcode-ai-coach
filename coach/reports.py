from datetime import timedelta
from html import escape
from pathlib import Path
from statistics import mean
from string import Template
from urllib.parse import quote

from .catalog import CATALOG, DATA, url
from .journal import (
    SUBMISSION_LABELS,
    assistance,
    attempt_label,
    series_label,
    test_summary,
    write,
)
from .scheduler import due_ids, readiness, recommend, reviewed, summarize, topic_stats
from .scoring import score_label

LABELS = {
    "evidence": "测试与证据",
    "time_complexity": "时间复杂度",
    "space_complexity": "空间复杂度",
    "strength": "做得好的地方",
    "mistake": "失误与边界",
    "next_change": "下一次修改",
    "python_lesson": "Python 笔记",
    "comparison": "参考比较",
}


def problem_label(pid):
    problem = CATALOG[pid]
    return f"#{pid} {problem['title']} · {problem['difficulty']}"


def journal_view(sessions, root, profiles):
    entries = []
    growth = ["# 成长档案", ""]
    for session in reversed(sessions):
        pid = session["problem"]
        folder = session["folder"]
        attempts = session["versions"]
        started = session["day"]
        title = problem_label(pid)
        draft = quote((folder / "work.py").relative_to(root).as_posix())
        dates = " ".join(v["submitted_on"] for v in attempts if v.get("submitted_on"))
        entries.append(
            f'<li data-started-on="{started}" data-submission-dates="{escape(dates)}">'
            f'<a href="../{draft}">{escape(title)}</a>'
            f'<span>{folder.name} <span class="day-result"></span></span></li>'
        )

        mode = "模拟面试" if session["mode"] == "mock" else "日常练习"
        growth.extend([
            f"## {started} · {title} · {folder.name}",
            "",
            f"{mode} · {len(attempts)} 次提交 · [作答](../{draft})",
            "",
        ])
        reviewed_attempts = reviewed(session)
        if reviewed_attempts:
            first = reviewed_attempts[0]["review"]["score"]
            last = reviewed_attempts[-1]["review"]["score"]
            previous = [r for r in profiles[pid]["rounds"] if r["day"] < started]
            trend = f"复习基准 · 首稿 {first} → 当前 {last} 分"
            if previous:
                score = reviewed(previous[-1])[0]["review"]["score"]
                trend += f" · 跨轮首稿 {first - score:+d} 分"
            growth.extend([trend, ""])

        for event in assistance(folder):
            label = "提示" if event["kind"] == "hint" else "查阅"
            growth.extend([f"- {label} · {escape(event['text'], quote=False)}", ""])

        report = folder / "report.md"
        for attempt in attempts:
            submitted = attempt.get("submitted_on") or "提交日期未记录"
            review = attempt["review"]
            status = SUBMISSION_LABELS[attempt["status"]]
            if attempt["latest_run"]:
                status += f" · {test_summary(attempt)}"
            directory = folder / attempt["directory"]
            snapshot = quote((directory / "solution.py").relative_to(root).as_posix())
            links = [f"[代码快照](../{snapshot})"]
            approach = directory / "approach.md"
            if approach.is_file():
                links.append(f"[原始思路](../{quote(approach.relative_to(root).as_posix())})")
            if report.is_file():
                href = quote(report.relative_to(root).as_posix())
                links.append(f"[测试与评审](../{href}#{attempt['name']})")
            independence = "独立首稿" if attempt["independent"] else "有辅助或反馈"
            growth.extend([
                f"### {attempt_label(attempt)} · {submitted}",
                "",
                f"{series_label(attempt.get('series_id'), attempt['series_title'])} · "
                f"{attempt['minutes']} 分钟 · {status} · {independence} · {attempt['hints']} 次提示",
                "",
                " · ".join(links),
                "",
            ])
            if review:
                scores = review["scores"]
                rating = score_label(review)
                if review.get("report_scores"):
                    rating += f" · 复习基准 {review['score']}/100"
                growth.extend([
                    rating,
                    "",
                    f"五项评分（满分 4） · 正确 {scores['correctness']} · 效率 {scores['efficiency']} · "
                    f"Python {scores['python']} · 表达 {scores['communication']} · 测试 {scores['testing']}",
                    "",
                    *[f"- **{label}**　{escape(review[key], quote=False)}" for key, label in LABELS.items()],
                    "",
                ])
        if attempts:
            problem = CATALOG[pid]
            references = [f"[Doocs 题解]({problem['doocs']})"]
            if problem["endless"]:
                references.append(f"[灵茶精选]({problem['endless']})")
            growth.extend([" · ".join(references), ""])
        else:
            growth.extend(["尚未提交。", ""])
    if not sessions:
        growth.extend(["暂无练习记录。", ""])
    return "".join(entries), "\n".join(growth).rstrip() + "\n"


def accepted_attempts_view(sessions, root):
    accepted = [
        (session, attempt)
        for session in sessions
        for attempt in session["versions"]
        if attempt["status"] == "successful"
    ]
    if not accepted:
        return (
            '<p class="empty">还没有最近一次本地回归测试全部通过的提交；'
            "失败、错误、跳过和待测记录不会显示。</p>"
        )

    accepted.sort(
        key=lambda item: (
            item[0]["problem"],
            item[1]["series_title"].casefold(),
            item[1].get("submitted_on", ""),
            item[1]["name"],
        )
    )
    rows = []
    for session, attempt in accepted:
        pid = session["problem"]
        folder = session["folder"] / attempt["directory"]
        snapshot = quote((folder / "solution.py").relative_to(root).as_posix())
        report = session["folder"] / "report.md"
        report_link = ""
        if report.is_file():
            href = quote(report.relative_to(root).as_posix())
            report_link = f' · <a href="../{href}#{attempt["name"]}">评审</a>'
        review = attempt["review"]
        time_complexity = review["time_complexity"] if review else "待评审"
        space_complexity = review["space_complexity"] if review else "待评审"
        rating = score_label(review) if review else "待评审"
        series_id = attempt.get("series_id") or "旧记录"
        rows.append(
            "<tr>"
            f'<td><a href="{escape(url(CATALOG[pid]), quote=True)}">'
            f"{escape(problem_label(pid))}</a></td>"
            f'<td><strong>{escape(series_id)}</strong>'
            f'<span class="muted">{escape(attempt["series_title"])}</span></td>'
            f'<td>{escape(attempt_label(attempt))}'
            f'<span class="muted">{escape(session["folder"].name)} · '
            f'{escape(attempt.get("submitted_on", "日期未记录"))}</span></td>'
            f'<td>{escape(test_summary(attempt))}</td>'
            f'<td>{escape(time_complexity)}</td>'
            f'<td>{escape(space_complexity)}</td>'
            f'<td>{escape(rating)}</td>'
            f'<td><a href="../{snapshot}">代码</a>{report_link}</td>'
            "</tr>"
        )
    return (
        '<div class="table-wrap"><table class="accepted-table">'
        "<thead><tr>"
        '<th scope="col">题目</th><th scope="col">思路系列</th>'
        '<th scope="col">尝试 / 轮次</th><th scope="col">测试</th>'
        '<th scope="col">时间复杂度</th><th scope="col">空间复杂度</th>'
        '<th scope="col">评分</th><th scope="col">入口</th>'
        "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def render(root: Path, day):
    from .journal import history

    sessions = history(root, day)
    profiles = summarize(sessions)
    stats = topic_stats(profiles)
    picks, due = recommend(sessions, day), due_ids(profiles, day)
    score = readiness(profiles)
    rounds = [s for s in sessions if reviewed(s)]
    firsts = [reviewed(s)[0] for s in rounds]
    solved = [CATALOG[pid] for pid, p in profiles.items() if p["ever_solved"]]
    independent = (
        f"{100 * sum(v['independent'] and v['review']['solved'] for v in firsts) / len(firsts):.0f}%"
        if firsts
        else "—"
    )
    avg = f"{mean(v['minutes'] for v in firsts):.0f} 分" if firsts else "—"
    distribution = " / ".join(
        str(sum(p["difficulty"] == d for p in solved)) for d in ("Easy", "Medium", "Hard")
    )
    weak = sorted((st["score"], t) for t, st in stats.items() if st["score"] is not None)
    weak_text = "、".join(f"{t}（{n}）" for n, t in weak[:3]) or "首次评审后显示"
    due_text = "、".join(problem_label(pid) for pid in due) or "目前没有到期题目"
    dates = [day - timedelta(days=i) for i in reversed(range(7))]
    versions = [v for s in sessions for v in s["versions"]]
    successful = [v.get("submitted_on") for v in versions if v["status"] == "successful"]
    failures = [v.get("submitted_on") for v in versions if v["status"] == "failed"]
    totals = [successful.count(d.isoformat()) for d in dates]
    failed_totals = [failures.count(d.isoformat()) for d in dates]
    entries, growth = journal_view(sessions, root, profiles)
    confidence = "—" if score is None else str(score)
    choices = "".join(
        f'<li><a href="{url(CATALOG[pid])}">{escape(problem_label(pid))}</a>'
        f' <span class="reason">· {escape(reason)}</span></li>'
        for pid, reason in picks
    )
    today = f'<ul class="picks">{choices}</ul>' if choices else "<p>今天没有推荐题目。</p>"
    accepted = accepted_attempts_view(sessions, root)
    body = f"""<section class="panel" id="today">
  <h2>今天练什么</h2>
  {today}
</section>
<section class="panel" id="accepted">
  <h2>已通过解法对比 · Accepted</h2>
  <p class="muted">仅展示最近一次本地回归测试全部通过的快照，不代表 LeetCode 在线判题结果。</p>
  {accepted}
</section>
<section class="panel" id="log">
  <h2>练习记录</h2>
  <div class="calendar-controls" hidden>
    <label for="practice-date">日期</label>
    <input id="practice-date" type="date">
    <button type="button" id="practice-today">今天</button>
  </div>
  <p id="practice-empty" class="empty" role="status" hidden>当天没有开题或提交。</p>
  <ul id="practice-entries" class="entries">{entries}</ul>
</section>
<p><a href="growth.md">查看详细记录</a></p>"""
    out = root / "progress"
    template = Template((DATA / "page.html").read_text("utf-8"))
    write(out / "index.html", template.substitute(body=body))
    write(out / "growth.md", growth)
    lines = [
        "# 练习手记",
        "",
        f"更新于 {day}。",
        "",
        f"- 已解 {len(solved)} 题 · Easy / Medium / Hard　{distribution}",
        f"- 独立解出率 {independent} · 平均首稿用时 {avg} · 面试准备度 {confidence}/100",
        f"- 到期复习　{due_text}",
        f"- 已练方向首稿最低　{weak_text}",
        "",
        "## 最近七天",
        "",
        *[
            f"- {d}　{n} 次成功提交 · {failed} 次失败尝试"
            for d, n, failed in zip(dates, totals, failed_totals, strict=True)
        ],
        "",
        "## 方向覆盖",
        "",
        "|方向|已评 / 总数|已巩固|平均首稿|",
        "|---|---:|---:|---:|",
        *[
            f"|{t}|{s['count']} / {s['total']}|{s['mastered']}|{s['score'] if s['score'] is not None else '—'}|"
            for t, s in stats.items()
        ],
        "",
        "## 复习日历",
        "",
        *[
            f"- {p['due']} · {problem_label(i)}"
            for i, p in sorted(profiles.items(), key=lambda x: x[1]["due"])
        ],
        "",
        "[成长档案](growth.md) · [互动面板](index.html)",
        "",
    ]
    write(out / "dashboard.md", "\n".join(lines))
