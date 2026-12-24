import json
from datetime import timedelta
from html import escape
from pathlib import Path
from statistics import mean
from string import Template
from urllib.parse import quote

from .catalog import CATALOG, DATA, TOPICS, url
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


def difficulty_badge(difficulty):
    level = difficulty.lower()
    return (
        f'<span class="difficulty-badge difficulty-{escape(level, quote=True)}">'
        f'{escape(difficulty)}</span>'
    )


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


def accepted_attempts_view(sessions, root, problem_data=None):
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
        problem = CATALOG[pid]
        progress = (problem_data or {}).get(pid, {})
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
        search = " ".join(
            (str(pid), problem["title"], problem["title_zh"], problem["topic"])
        )
        rows.append(
            f'<tr data-filter-row data-topic="{escape(problem["topic"], quote=True)}"'
            f' data-difficulty="{escape(problem["difficulty"], quote=True)}"'
            f' data-status="{progress.get("state", "solved")}"'
            f' data-due="{str(progress.get("due", False)).lower()}"'
            f' data-search="{escape(search, quote=True)}">'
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


def _review_dimensions(review):
    if not review:
        return "尚未评审"
    scores = review["scores"]
    return " · ".join(
        f"{label} {scores[key]}/4"
        for key, label in (
            ("correctness", "正确性"),
            ("efficiency", "效率"),
            ("python", "Python"),
            ("communication", "表达"),
            ("testing", "测试"),
        )
    )


def roadmap_view(sessions, root, profiles, day):
    sessions_by_problem = {}
    for session in sessions:
        sessions_by_problem.setdefault(session["problem"], []).append(session)

    problems_by_topic = {topic: [] for topic in TOPICS}
    reviewed_attempts = []
    all_attempts = []
    first_submission_minutes = []
    total_minutes = 0

    for pid, problem in CATALOG.items():
        rounds = sessions_by_problem.get(pid, [])
        profile = profiles.get(pid)
        attempts = [(session, attempt) for session in rounds for attempt in session["versions"]]
        all_attempts.extend((pid, session, attempt) for session, attempt in attempts)
        reviewed_attempts.extend(
            (pid, session, attempt)
            for session, attempt in attempts
            if attempt["review"]
        )

        solved = bool(profile and profile["ever_solved"])
        due = bool(profile and profile["due"] <= day)
        latest_session = rounds[-1] if rounds else None
        latest_attempt = (
            latest_session["versions"][-1]
            if latest_session and latest_session["versions"]
            else None
        )
        active = bool(
            latest_session
            and (latest_attempt is None or latest_attempt["review"] is None)
        )
        if not rounds:
            state, state_label = "not-started", "未开始"
        elif solved:
            state, state_label = "solved", "已解"
            if active:
                state_label += " · 当前轮进行中"
        elif latest_attempt is None:
            state, state_label = "in-progress", "进行中"
        elif latest_attempt["review"]:
            state, state_label = "reviewed-unresolved", "已评审 · 待巩固"
        elif latest_attempt["status"] == "successful":
            state, state_label = "awaiting-review", "测试通过 · 待评审"
        elif latest_attempt["status"] == "failed":
            state, state_label = "needs-revision", "测试未通过"
        else:
            state, state_label = "awaiting-test", "待测试"

        tested = sum(attempt["latest_run"] is not None for _, attempt in attempts)
        passed = sum(attempt["status"] == "successful" for _, attempt in attempts)
        hints = sum(
            event["kind"] == "hint"
            for session in rounds
            for event in assistance(session["folder"])
        )
        first_minutes = attempts[0][1]["minutes"] if attempts else None
        if first_minutes is not None:
            first_submission_minutes.append(first_minutes)
        total_minutes += sum(
            session["versions"][-1]["minutes"]
            for session in rounds
            if session["versions"]
        )
        latest_review = next(
            (attempt["review"] for _, attempt in reversed(attempts) if attempt["review"]),
            None,
        )
        due_label = (
            f"{'到期 · ' if due else ''}{profile['due'].isoformat()}"
            if profile
            else "—"
        )
        last_submission = next(
            (
                attempt.get("submitted_on")
                for _, attempt in reversed(attempts)
                if attempt.get("submitted_on")
            ),
            "—",
        )
        if latest_session:
            target = latest_session["folder"] / "work.py"
        else:
            target = root / "practice" / f"{pid:04}-{problem['slug']}" / "README.md"
        href = (
            f"../{quote(target.relative_to(root).as_posix())}"
            if target.is_file()
            else url(problem)
        )
        row = {
            "id": pid,
            "topic": problem["topic"],
            "difficulty": problem["difficulty"],
            "title": problem["title"],
            "title_zh": problem["title_zh"],
            "href": href,
            "state": state,
            "state_label": state_label,
            "solved": solved,
            "started": bool(rounds),
            "active": active,
            "due": due,
            "due_label": due_label,
            "attempt_count": len(attempts),
            "tested": tested,
            "passed": passed,
            "first_minutes": first_minutes,
            "hints": hints,
            "latest_review": latest_review,
            "last_submission": last_submission,
        }
        problems_by_topic[problem["topic"]].append(row)

    topic_sections = []
    for topic in TOPICS:
        items = problems_by_topic[topic]
        solved = sum(item["solved"] for item in items)
        started = sum(item["started"] for item in items)
        active = sum(item["active"] for item in items)
        due = sum(item["due"] for item in items)
        expanded = " open" if active else ""
        topic_sections.append(
            f'<details class="topic-group" data-topic-group="{escape(topic, quote=True)}"'
            f' data-active="{str(bool(active)).lower()}"{expanded}>'
            "<summary>"
            f'<span class="topic-name">{escape(topic)}</span>'
            f'<span class="topic-count">{solved}/{len(items)} 已解 · {started} 已开始'
            f' · {active} 进行中 · {due} 到期</span>'
            f'<progress value="{solved}" max="{len(items)}" '
            f'aria-label="{escape(topic, quote=True)} 已解 {solved}/{len(items)}"></progress>'
            "</summary>"
            '<div class="table-wrap" tabindex="0" role="region" '
            f'aria-label="{escape(topic, quote=True)} 题目与表现表">'
            '<table class="roadmap-table">'
            "<thead><tr>"
            '<th scope="col">题目</th><th scope="col">难度</th>'
            '<th scope="col">状态</th><th scope="col">尝试 / 通过</th>'
            '<th scope="col">首稿 / 提示</th><th scope="col">最近评审</th>'
            '<th scope="col">下次复习</th>'
            "</tr></thead><tbody>"
            + "".join(_roadmap_row(item) for item in items)
            + "</tbody></table></div></details>"
        )

    total = len(CATALOG)
    solved = sum(
        profile["ever_solved"]
        for profile in profiles.values()
    )
    started = sum(bool(items) for items in sessions_by_problem.values())
    active = sum(
        item["active"]
        for items in problems_by_topic.values()
        for item in items
    )
    tested = sum(attempt["latest_run"] is not None for _, _, attempt in all_attempts)
    passed = sum(attempt["status"] == "successful" for _, _, attempt in all_attempts)
    due = sum(
        profile["due"] <= day
        for profile in profiles.values()
    )
    average_first = (
        f"{mean(first_submission_minutes):.0f} 分钟 · n={len(first_submission_minutes)}"
        if first_submission_minutes
        else "暂无"
    )
    summary = (
        '<div class="metric-grid">'
        f'<article class="metric"><h3>第一轮题目</h3><strong>{solved}/{total}</strong>'
        '<span>已解 / catalog scope</span></article>'
        f'<article class="metric"><h3>已开始</h3><strong>{started}</strong>'
        f'<span>其中 {active} 题当前进行中</span></article>'
        f'<article class="metric"><h3>本地全通过快照</h3><strong>{passed}/{tested}</strong>'
        '<span>通过数 / 已测试快照</span></article>'
        f'<article class="metric"><h3>待复习</h3><strong>{due}</strong>'
        '<span>按复习计划计算</span></article>'
        f'<article class="metric"><h3>记录用时</h3><strong>{total_minutes} 分钟</strong>'
        '<span>每轮只取最后一次累计用时</span></article>'
        f'<article class="metric"><h3>首稿用时</h3><strong>{average_first}</strong>'
        '<span>按已提交题目计算</span></article>'
        "</div>"
    )
    roadmap = (
        '<section class="panel" id="roadmap" data-scope-total="'
        f'{total}" data-solved="{solved}">'
        "<h2>第一轮 Roadmap · 全题库 Scope</h2>"
        '<p class="muted">每题按 catalog 的主分类只计一次；“已解”需本地测试全通过并完成评审。'
        "测试通过不代表 LeetCode 在线 AC。</p>"
        '<div class="roadmap-filters">'
        '<div class="filter-field filter-search"><label for="scope-search">搜索题目</label>'
        '<input id="scope-search" type="search" placeholder="编号、英文或中文题名"></div>'
        '<div class="filter-field"><label for="topic-filter">Topic</label><select id="topic-filter">'
        '<option value="">全部 Topic</option>'
        + "".join(f'<option value="{escape(topic, quote=True)}">{escape(topic)}</option>' for topic in TOPICS)
        + "</select></div>"
        '<div class="filter-field"><label for="difficulty-filter">难度</label><select id="difficulty-filter">'
        '<option value="">全部难度</option><option>Easy</option><option>Medium</option><option>Hard</option>'
        "</select></div>"
        '<div class="filter-field"><label for="status-filter">状态</label><select id="status-filter">'
        '<option value="">全部状态</option>'
        '<option value="not-started">未开始</option><option value="in-progress">进行中</option>'
        '<option value="awaiting-test">待测试</option><option value="awaiting-review">待评审</option>'
        '<option value="needs-revision">测试未通过</option><option value="reviewed-unresolved">已评审待巩固</option>'
        '<option value="solved">已解</option></select></div>'
        '<label class="due-filter"><input id="due-only" type="checkbox">仅看待复习</label>'
        '<button type="button" id="scope-reset">重置筛选</button>'
        "</div>"
        f'<p id="scope-result-count" class="muted" aria-live="polite">显示 {total}/{total} 题</p>'
        '<p id="scope-empty" class="empty" role="status" hidden>没有符合条件的题目。</p>'
        '<div class="topic-groups">'
        + "".join(topic_sections)
        + "</div></section>"
    )
    metrics = {
        "summary": summary,
        "roadmap": roadmap,
        "problems": {
            item["id"]: item
            for items in problems_by_topic.values()
            for item in items
        },
        "dimensions": reviewed_attempts,
        "counts": {
            "solved": solved,
            "total": total,
            "started": started,
            "active": active,
            "tested": tested,
            "passed": passed,
            "due": due,
            "average_first": average_first,
        },
    }
    return metrics


def _roadmap_row(item):
    review = item["latest_review"]
    score = score_label(review) if review else "尚无评审"
    dimensions = _review_dimensions(review)
    due_class = " due" if item["due"] else ""
    due_text = item["due_label"]
    search = " ".join(
        (str(item["id"]), item["title"], item["title_zh"], item["topic"])
    )
    return (
        f'<tr id="problem-{item["id"]}" data-filter-row data-topic="{escape(item["topic"], quote=True)}"'
        f' data-difficulty="{escape(item["difficulty"], quote=True)}"'
        f' data-status="{item["state"]}" data-due="{str(item["due"]).lower()}"'
        f' data-search="{escape(search, quote=True)}">'
        f'<td><a href="{escape(item["href"], quote=True)}">#{item["id"]} '
        f'{escape(item["title"])}</a><span class="muted">{escape(item["title_zh"])}</span></td>'
        f'<td>{difficulty_badge(item["difficulty"])}</td>'
        f'<td><span class="status status-{item["state"]}">{escape(item["state_label"])}</span></td>'
        f'<td>{item["attempt_count"]} 次 · {item["passed"]}/{item["tested"]} 通过</td>'
        f'<td>{item["first_minutes"] if item["first_minutes"] is not None else "—"} 分钟'
        f'<span class="muted">{item["hints"]} 次提示</span></td>'
        f'<td>{escape(score)}<span class="muted">{escape(dimensions)}</span></td>'
        f'<td class="due-date{due_class}">{escape(due_text)}</td></tr>'
    )


def performance_view(sessions, root, problem_data):
    dimensions = (
        ("correctness", "正确性"),
        ("efficiency", "效率"),
        ("python", "Python"),
        ("communication", "表达"),
        ("testing", "自主测试"),
    )
    reviewed_attempts = [
        (session, attempt)
        for session in sessions
        for attempt in session["versions"]
        if attempt["review"]
    ]
    average_cards = []
    for key, label in dimensions:
        values = [attempt["review"]["scores"][key] for _, attempt in reviewed_attempts]
        value = f"{mean(values):.1f}/4" if values else "—"
        average_cards.append(
            f'<article class="dimension"><h3>{label}</h3><strong>{value}</strong>'
            f'<span>n={len(values)} 份评审</span></article>'
        )

    trend = []
    attempt_rows = []
    for session in sessions:
        pid = session["problem"]
        problem = CATALOG[pid]
        state = problem_data[pid]
        for attempt in session["versions"]:
            review = attempt["review"]
            if review:
                attempt_state = "solved" if review["solved"] else "reviewed-unresolved"
            elif attempt["status"] == "successful":
                attempt_state = "awaiting-review"
            elif attempt["status"] == "failed":
                attempt_state = "needs-revision"
            else:
                attempt_state = "awaiting-test"
            if review and review.get("report_scores"):
                scores = review["report_scores"]
                trend.append(
                    (
                        review["day"],
                        pid,
                        attempt["name"],
                        scores["solution"],
                        scores["interview"],
                    )
                )
            directory = session["folder"] / attempt["directory"]
            snapshot = quote((directory / "solution.py").relative_to(root).as_posix())
            report = session["folder"] / "report.md"
            report_link = ""
            if report.is_file():
                href = quote(report.relative_to(root).as_posix())
                report_link = f' · <a href="../{href}#{attempt["name"]}">评审</a>'
            run = attempt["latest_run"]
            test_text = test_summary(attempt) if run else "待测试"
            state_label = SUBMISSION_LABELS[attempt["status"]]
            if review:
                state_label = "已解" if review["solved"] else "已评审"
            review_score = score_label(review) if review else "待评审"
            complexity = (
                f'{review["time_complexity"]} / {review["space_complexity"]}'
                if review
                else "待评审"
            )
            report_scores = review.get("report_scores") if review else None
            report_score_text = (
                f'答案 {report_scores["solution"]}/100 · 面试 {report_scores["interview"]}/100'
                if report_scores
                else ""
            )
            report_scores_html = (
                f'<span class="muted">{escape(report_score_text)}</span>'
                if report_score_text
                else ""
            )
            date = attempt.get("submitted_on") or session["day"]
            search = " ".join(
                (str(pid), problem["title"], problem["title_zh"], problem["topic"])
            )
            attempt_rows.append(
                f'<tr data-filter-row data-topic="{escape(problem["topic"], quote=True)}"'
                f' data-difficulty="{escape(problem["difficulty"], quote=True)}"'
                f' data-status="{attempt_state}" data-due="{str(state["due"]).lower()}"'
                f' data-search="{escape(search, quote=True)}">'
                f'<td>{escape(date)}</td>'
                f'<td><a href="{escape(state["href"], quote=True)}">#{pid} '
                f'{escape(problem["title"])}</a><span class="muted">{escape(problem["topic"])} · '
                f'{difficulty_badge(problem["difficulty"])}</span></td>'
                f'<td>{escape(series_label(attempt.get("series_id"), attempt["series_title"]))}'
                f'<span class="muted">{escape(attempt_label(attempt))}</span></td>'
                f'<td>{attempt["minutes"]} 分</td>'
                f'<td>{escape(test_text)}<span class="muted">{escape(state_label)}</span></td>'
                f'<td>{escape(review_score)}<span class="muted">'
                f'{escape(_review_dimensions(review))}</span>'
                f'{report_scores_html}</td>'
                f'<td>{attempt["hints"]}</td><td>{escape(complexity)}</td>'
                f'<td><a href="../{snapshot}">代码</a>{report_link}</td></tr>'
            )

    trend.sort(key=lambda item: (item[0], item[1], item[2]))
    trend = trend[-12:]
    if len(trend) >= 4:
        width, height = 680, 220
        left, right, top, bottom = 42, 12, 12, 28
        plot_width = width - left - right
        plot_height = height - top - bottom
        def x(index):
            return left + plot_width * index / (len(trend) - 1)

        def y(value):
            return top + plot_height * (100 - value) / 100

        answer_points = " ".join(
            f"{x(index):.1f},{y(item[3]):.1f}" for index, item in enumerate(trend)
        )
        interview_points = " ".join(
            f"{x(index):.1f},{y(item[4]):.1f}" for index, item in enumerate(trend)
        )
        trend_chart = (
            '<svg class="score-chart" viewBox="0 0 680 220" role="img" '
            'aria-labelledby="score-chart-title score-chart-description">'
            '<title id="score-chart-title">答案分与面试分趋势</title>'
            '<desc id="score-chart-description">最近最多 12 次分项评审。'
            "实线表示答案分，虚线表示面试分；下方表格提供逐次具体分数。</desc>"
            '<line class="chart-grid" x1="42" y1="12" x2="668" y2="12"></line>'
            '<line class="chart-grid" x1="42" y1="102" x2="668" y2="102"></line>'
            '<line class="chart-grid" x1="42" y1="192" x2="668" y2="192"></line>'
            '<text x="4" y="16">100</text><text x="12" y="106">50</text>'
            '<text x="20" y="196">0</text>'
            f'<polyline class="answer-line" points="{answer_points}"></polyline>'
            f'<polyline class="interview-line" points="{interview_points}"></polyline>'
            "</svg>"
            '<p class="chart-legend"><span class="answer-key">答案分（实线）</span>'
            '<span class="interview-key">面试分（虚线）</span></p>'
        )
    else:
        trend_chart = (
            '<p class="empty">分项趋势需要至少 4 次新格式评审；'
            f"当前有 {len(trend)} 次，先显示逐次评分记录。</p>"
        )

    if attempt_rows:
        tracker = (
            '<div class="table-wrap" tabindex="0" role="region" '
            'aria-label="可横向滚动的全部提交表现表">'
            '<table class="tracker-table"><thead><tr>'
            '<th scope="col">日期</th><th scope="col">题目 / Topic</th>'
            '<th scope="col">解法 / 尝试</th><th scope="col">用时</th>'
            '<th scope="col">测试 / 状态</th><th scope="col">评分与能力 / 答案·面试分</th>'
            '<th scope="col">提示</th><th scope="col">时间 / 空间</th>'
            '<th scope="col">入口</th></tr></thead><tbody>'
            + "".join(attempt_rows)
            + "</tbody></table></div>"
        )
    else:
        tracker = '<p class="empty">暂无提交快照；开题后将记录每次提交的测试与评审。</p>'

    return (
        '<section class="panel" id="performance">'
        "<h2>Performance tracker · 表现追踪</h2>"
        '<p class="muted">评分基于已归档评审；用时按每轮最后一次累计分钟计，不把同轮多次提交重复相加。'
        "测试通过只代表本地回归测试结果。</p>"
        '<div class="dimension-grid">'
        + "".join(average_cards)
        + "</div>"
        + trend_chart
        + '<details class="attempt-details" open>'
        f'<summary>全部提交快照 · {len(attempt_rows)} 次</summary>'
        + tracker
        + "</details></section>"
    )


def activity_view(dates, totals, failed_totals):
    maximum = max((*totals, *failed_totals), default=0) or 1
    rows = []
    for day, passed, failed in zip(dates, totals, failed_totals, strict=True):
        rows.append(
            f"<tr><th scope=\"row\">{day.isoformat()}</th>"
            f'<td>{passed}<progress value="{passed}" max="{maximum}" '
            f'aria-label="{day.isoformat()} 全通过快照 {passed}"></progress></td>'
            f'<td>{failed}</td><td>{passed + failed}</td></tr>'
        )
    return (
        '<section class="panel" id="activity">'
        "<h2>最近 7 天 · 练习节奏</h2>"
        '<div class="table-wrap"><table class="activity-table">'
        "<thead><tr><th scope=\"col\">日期</th><th scope=\"col\">全通过快照</th>"
        "<th scope=\"col\">未全通过快照</th><th scope=\"col\">提交合计</th></tr></thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody></table></div></section>"
    )


def calendar_view(sessions, day):
    dates = {}

    def daily(day, pid):
        if not day:
            return None
        record = dates.setdefault(day, {"problems": set(), "minutes": 0, "submissions": 0})
        record["problems"].add(pid)
        return record

    for session in sessions:
        pid = session["problem"]
        daily(session["day"], pid)
        previous_minutes = 0
        for attempt in session["versions"]:
            record = daily(attempt.get("submitted_on"), pid)
            cumulative_minutes = attempt.get("minutes") or 0
            if record is not None:
                record["minutes"] += max(0, cumulative_minutes - previous_minutes)
                record["submissions"] += 1
            previous_minutes = max(previous_minutes, cumulative_minutes)

    entries = {
        date: {
            "questions": len(record["problems"]),
            "minutes": record["minutes"],
            "submissions": record["submissions"],
            "problems": [
                {"id": pid, "title": CATALOG[pid]["title"]}
                for pid in sorted(record["problems"])
            ],
        }
        for date, record in dates.items()
    }
    payload = json.dumps(entries, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<section class="panel" id="calendar" data-current-date="{day.isoformat()}">
  <div class="calendar-heading">
    <div><h2>Calendar · 每日打卡</h2><p class="muted">按天汇总练习题数、记录用时和 submissions</p></div>
    <div class="calendar-year-controls" aria-label="选择年份">
      <button type="button" id="calendar-year-prev" aria-label="上一年">‹</button>
      <h3 id="calendar-year" aria-live="polite"></h3>
      <button type="button" id="calendar-year-next" aria-label="下一年">›</button>
    </div>
  </div>
  <p id="calendar-year-summary" class="calendar-year-summary"></p>
  <div class="calendar-chart-scroll" tabindex="0" aria-label="全年打卡日历，可横向滚动">
    <div class="calendar-chart">
      <div id="calendar-months" class="calendar-months" aria-hidden="true"></div>
      <div class="calendar-week-labels" aria-hidden="true"><span>Mon</span><span>Wed</span><span>Fri</span></div>
      <div id="calendar-heatmap" class="calendar-heatmap" role="grid" aria-label="全年每日打卡记录"></div>
    </div>
  </div>
  <div class="calendar-footer">
    <span>少</span><span class="calendar-heat-cell" data-level="0"></span>
    <span class="calendar-heat-cell" data-level="1"></span><span class="calendar-heat-cell" data-level="2"></span>
    <span class="calendar-heat-cell" data-level="3"></span><span class="calendar-heat-cell" data-level="4"></span><span>多</span>
  </div>
  <div id="calendar-day-detail" class="calendar-day-detail" aria-live="polite"></div>
  <script id="calendar-data" type="application/json">{payload}</script>
</section>"""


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
    progress = roadmap_view(sessions, root, profiles, day)
    choices = "".join(
        f'<li><a href="{url(CATALOG[pid])}">{escape(problem_label(pid))}</a>'
        f' <span class="reason">· {escape(reason)}</span></li>'
        for pid, reason in picks
    )
    today = f'<ul class="picks">{choices}</ul>' if choices else "<p>今天没有推荐题目。</p>"
    accepted = accepted_attempts_view(sessions, root, progress["problems"])
    due_items = "".join(
        f'<li><a href="{escape(progress["problems"][pid]["href"], quote=True)}">'
        f'{escape(problem_label(pid))}</a><span class="muted">'
        f'到期日 {escape(progress["problems"][pid]["due_label"])}</span></li>'
        for pid in due
    )
    due_section = (
        f'<ul class="due-list">{due_items}</ul>'
        if due_items
        else '<p class="empty">目前没有到期复习。</p>'
    )
    performance = performance_view(sessions, root, progress["problems"])
    activity = activity_view(dates, totals, failed_totals)
    calendar = calendar_view(sessions, day)
    body = f"""<section class="panel" id="today">
  <h2>今天练什么</h2>
  {today}
</section>
<nav class="section-nav" aria-label="进度总览导航">
  <a href="#overview">总览</a><a href="#calendar">Calendar</a><a href="#roadmap">第一轮路线图</a>
  <a href="#performance">表现追踪</a><a href="#accepted">已通过解法</a>
  <a href="#activity">练习节奏</a><a href="#log">练习记录</a>
</nav>
<section class="panel" id="overview">
  <h2>整体进度 · 唯一题目口径</h2>
  <p class="muted">总题数按 catalog 中的唯一题目计算；topic 是主分类，每题只计入一个 topic。解题通过数与待复习数分开显示，不互相覆盖。</p>
  {progress["summary"]}
  <h3>到期复习</h3>
  {due_section}
</section>
{progress["roadmap"]}
{calendar}
{performance}
<section class="panel" id="accepted">
  <h2>已通过解法对比 · Accepted</h2>
  <p class="muted">仅展示最近一次本地回归测试全部通过的快照，不代表 LeetCode 在线判题结果。</p>
  {accepted}
</section>
{activity}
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
<p class="detail-link"><a href="growth.md">查看详细记录</a></p>"""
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
