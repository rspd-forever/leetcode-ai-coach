import json
from datetime import timedelta
from html import escape
from pathlib import Path
from statistics import mean
from string import Template
from urllib.parse import quote

from .attempt_report import OUTCOMES
from .catalog import CATALOG, DATA, TOPICS, url
from .journal import (
    SUBMISSION_LABELS,
    assistance,
    attempt_label,
    group_attempts,
    series_label,
    test_summary,
    write,
)
from .learning_view import coaching_view, plan_view, review_view
from .plan import load_plan, plan_progress
from .scheduler import due_ids, readiness, recommend, reviewed, summarize, topic_stats
from .scoring import COACHING, INTERVIEW, SOLUTION, score_label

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


def practice_url(relative_path, fragment=""):
    path = quote(Path(relative_path).as_posix(), safe="/")
    return f"../{path}{fragment}"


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
        draft = practice_url((folder / "work.py").relative_to(root))
        dates = " ".join(v["submitted_on"] for v in attempts if v.get("submitted_on"))
        entries.append(
            f'<li data-started-on="{started}" data-submission-dates="{escape(dates)}">'
            f'<a href="{escape(draft, quote=True)}">{escape(title)}</a>'
            f'<span>{folder.name} <span class="day-result"></span></span></li>'
        )

        mode = "模拟面试" if session["mode"] == "mock" else "日常练习"
        growth.extend([
            f"## {started} · {title} · {folder.name}",
            "",
            f"{mode} · {len(attempts)} 次提交 · [作答]({draft})",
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
            links = [
                f"[代码快照]({practice_url((directory / 'solution.py').relative_to(root))})"
            ]
            approach = directory / "approach.md"
            if approach.is_file():
                links.append(f"[原始思路]({practice_url(approach.relative_to(root))})")
            if report.is_file():
                links.append(
                    f"[测试与评审]({practice_url(report.relative_to(root), '#' + attempt['name'])})"
                )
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


def history_link(session, attempt):
    anchor = f'history-{session["problem"]}-{session["folder"].name}-{attempt["name"]}'
    return f'<a href="#{escape(anchor)}">{escape(attempt_label(attempt))}</a>'


def history_feedback(review):
    if not review:
        return '<p class="muted">本次尚未评审。</p>'
    parts = [
        f'<p><b>{label}</b>　{escape(review[key])}</p>'
        for key, label in LABELS.items()
        if key != "evidence" and review.get(key)
    ]
    if coaching := review.get("coaching"):
        parts.append(
            '<details><summary>关键条件与面试追问</summary>'
            + "".join(
                f'<p><b>{label}</b>　{escape(coaching[key])}</p>'
                for key, label in COACHING.items() if coaching.get(key)
            )
            + "</details>"
        )
    if scores := review.get("report_scores"):
        points = " · ".join(
            f'{label} {scores["points"][key]}/{limit}'
            for key, (label, limit) in SOLUTION.items()
        )
        breakdown = [f"<p>{points}</p>"]
        for loss in scores["deductions"]:
            label = SOLUTION[loss["category"]][0]
            line = f'第 {loss["line"]} 行 · ' if loss.get("line") else ""
            breakdown.append(
                f'<p>{line}{label} −{loss["points"]} 分 · {escape(loss["reason"])}</p>'
            )
        breakdown.append(f'<p>独立性 {scores["independence"]}/20</p>')
        for key, (label, limit) in INTERVIEW.items():
            item = review["rubric"][key]
            breakdown.append(f'<p>{label} {item["points"]}/{limit} · {escape(item["reason"])}</p>')
        parts.insert(0, '<details><summary>分项评分与扣分依据</summary>'
                     + "".join(breakdown) + "</details>")
    return "".join(parts)


def history_cases(run):
    if not run:
        return '<p class="muted">尚未运行测试。</p>'
    cases = []
    for case in run["cases"]:
        outcome = OUTCOMES.get(case["outcome"], "未知")
        fields = "".join(
            f'<div>{label} <code>{escape(str(case[key]))}</code></div>'
            for key, label in (("input", "输入"), ("expected", "预期"), ("actual", "实际"))
            if key in case
        )
        cases.append(f'<li>{outcome} · {escape(case["name"])}{fields}</li>')
    return (
        f'<details><summary>最近测试 · {run["day"]} · {len(cases)} 个用例</summary>'
        f'<ol>{"".join(cases)}</ol></details>'
    )


def best_attempt_labels(attempts):
    rated = {
        a["name"]: a["review"]["report_scores"]
        for a in attempts
        if a["status"] == "successful" and (a["review"] or {}).get("report_scores")
    }
    if not rated:
        return {}
    labels = {name: [] for name in rated}
    for key, label in (("solution", "答案最高"), ("interview", "面试最高")):
        best = max(scores[key] for scores in rated.values())
        winners = [name for name, scores in rated.items() if scores[key] == best]
        for name in winners:
            labels[name].append(("并列" if len(winners) > 1 else "") + label)
    return {name: " · ".join(items) for name, items in labels.items() if items}


def history_attempt(attempt, folder, root, anchor, spent, highlight):
    review = attempt["review"]
    run = attempt["latest_run"]
    badge = f'<mark class="attempt-best">★ {highlight}</mark>' if highlight else ""
    directory = folder / attempt["directory"]
    links = [f'<a href="{practice_url(directory / "solution.py")}">代码快照</a>']
    if (root / directory / "approach.md").is_file():
        links.append(f'<a href="{practice_url(directory / "approach.md")}">当次思路</a>')
    if (root / folder / "report.md").is_file() and (run or review):
        report = practice_url(folder / "report.md", "#" + attempt["name"])
        links.append(f'<a href="{escape(report)}">完整成绩单与测试证据</a>')
    status = SUBMISSION_LABELS[attempt["status"]]
    if run:
        status += " · " + test_summary(attempt)
    return (
        f'<details class="history-attempt" id="{anchor}-{escape(attempt["name"])}">'
        f'<summary><strong>{escape(attempt_label(attempt))}</strong> · '
        f'{escape(attempt.get("submitted_on") or "日期未记录")} · 本次 {spent} 分钟'
        f'<span>{escape(status)}</span>'
        f'<span>{escape(score_label(review)) if review else "待评审"}</span>{badge}</summary>'
        f'<div class="attempt-body"><div>本轮累计 {attempt["minutes"]} 分钟 · '
        f'提示 {attempt["hints"]} 次 · {"已查阅参考" if attempt["consulted"] else "未查阅参考"}</div>'
        f'<div>{" · ".join(links)}</div>{history_cases(run)}{history_feedback(review)}</div>'
        '</details>'
    )


def history_round(session, root):
    folder = session["folder"].relative_to(root)
    anchor = f'history-{session["problem"]}-{escape(folder.name)}'
    methods = group_attempts(session["versions"])
    spent = {}
    elapsed = 0
    for attempt in session["versions"]:
        cumulative = max(elapsed, attempt["minutes"] or 0)
        spent[attempt["name"]] = cumulative - elapsed
        elapsed = cumulative

    links = [
        f'<a href="{practice_url(folder / name)}">{label}</a>'
        for name, label in (("work.py", "当前草稿"), ("approach.md", "思路"), ("notes.md", "笔记"))
        if (session["folder"] / name).is_file()
    ]
    parts = [
        f'<details class="history-round" id="{anchor}" open><summary>'
        f'{escape(folder.name)} · {session["day"]} · {len(session["versions"])} 次提交'
        f' · {elapsed} 分钟</summary>',
        " · ".join(links),
    ]
    if not methods:
        parts.append('<p class="muted">已开题，尚未提交。</p>')
    for method in methods:
        attempts = method["attempts"]
        duration = sum(spent[a["name"]] for a in attempts)
        parts.append(
            '<details class="history-method" open><summary>'
            f'{escape(method["id"] or "旧记录")} · {escape(method["title"])}'
            f' · {len(attempts)} 次尝试 · {duration} 分钟</summary>'
        )
        highlights = best_attempt_labels(attempts)
        parts.extend(
            history_attempt(a, folder, root, anchor, spent[a["name"]], highlights.get(a["name"]))
            for a in attempts
        )
        parts.append("</details>")
    parts.append("</details>")
    return "".join(parts), elapsed


def problem_history_view(sessions, root):
    groups = {}
    for session in sessions:
        groups.setdefault(session["problem"], []).append(session)
    if not groups:
        return '<p class="muted">开题后，这里会显示每道题的练习记录。</p>'

    rows = []
    ordered = sorted(groups.items(), key=lambda item: (item[1][0]["day"], item[0]))
    for position, (pid, rounds) in enumerate(ordered, start=1):
        problem = CATALOG[pid]
        started = rounds[0]["day"]
        topic = escape(problem["topic"])
        keywords = escape(" ".join((problem["title"], problem["title_zh"], problem["topic"])))
        attempts = [a for session in rounds for a in session["versions"]]
        titles = {a["series_title"].strip().casefold() for a in attempts}
        latest = rounds[-1]["versions"]
        status = SUBMISSION_LABELS[latest[-1]["status"]] if latest else "未提交"
        review = next((a["review"] for a in reversed(attempts) if a["review"]), None)
        rating = escape(score_label(review)) if review else "暂无评分"
        if review and (scores := review.get("report_scores")):
            rating = (
                f'<span>答案 <b>{scores["solution"]}</b></span>'
                f'<span>面试 <b>{scores["interview"]}</b></span>'
            )
        state = latest[-1]["status"] if latest else "draft"
        rendered = [history_round(session, root) for session in reversed(rounds)]
        minutes = sum(duration for _, duration in rendered)
        rows.append(
            f'<details class="history-item" id="history-{pid}" data-number="{pid}" '
            f'data-start="{started}" data-keywords="{keywords}"><summary>'
            f'<strong>{escape(problem_label(pid))}'
            f'<small>{topic} · 第 {position} 题 · 首练 <time datetime="{started}">{started}</time></small></strong>'
            f'<span>{len(rounds)} 轮 · {len(titles)} 种解法 · {len(attempts)} 次提交 · {minutes} 分钟</span>'
            f'<span class="history-status {state}">{status}</span>'
            f'<span class="history-scores">{rating}</span></summary>'
            f'<a href="{escape(url(CATALOG[pid]))}">LeetCode 原题 ↗</a>'
            + "".join(body for body, _ in rendered) + "</details>"
        )
    return (
        '<div class="roadmap-filters history-controls">'
        '<div class="filter-field"><label for="history-search">搜索题目</label>'
        '<input id="history-search" type="search" placeholder="题号、中英文题名或算法类型"></div>'
        '<div class="filter-field"><label for="history-order">排序</label>'
        '<select id="history-order"><option value="first">练习顺序 · 最早优先</option>'
        '<option value="last">练习顺序 · 最新优先</option>'
        '<option value="number">题号 · 从小到大</option>'
        '<option value="reverse">题号 · 从大到小</option></select></div>'
        '<button type="button" id="history-clear">清空搜索</button></div>'
        '<details class="history-help"><summary>统计说明</summary>'
        '练习顺序按首次开题日期，同日按题号排列。同名解法跨轮合并计数。'
        '状态取最近一次提交，分数取最近一次评审，满分 100。星标分别标出同轮同解法中已通过测试的最高答案分和面试分，仅比较有双项评分的提交。</details>'
        '<div id="history-list">' + "".join(rows) + "</div>"
    )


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
        report = session["folder"] / "report.md"
        report_link = ""
        if report.is_file():
            report_link = (
                f' · <a href="{escape(practice_url(report.relative_to(root), "#" + attempt["name"]), quote=True)}">'
                "评审</a>"
            )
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
            f'<td>{history_link(session, attempt)}'
            f'<span class="muted">{escape(session["folder"].name)} · '
            f'{escape(attempt.get("submitted_on", "日期未记录"))}</span></td>'
            f'<td>{escape(test_summary(attempt))}</td>'
            f'<td>{escape(time_complexity)}</td>'
            f'<td>{escape(space_complexity)}</td>'
            f'<td>{escape(rating)}</td>'
            f'<td><a href="{escape(practice_url((folder / "solution.py").relative_to(root)), quote=True)}">代码</a>{report_link}</td>'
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


def _benchmark_summary(attempt):
    benchmark = attempt.get("benchmark")
    if not benchmark or not benchmark.get("cases"):
        return ""
    medians = [case["time_ms"]["median"] for case in benchmark["cases"]]
    peak = max(case["memory_mb"]["peak"] for case in benchmark["cases"])
    return f"本地基准中位数 {max(medians):.3f} ms · 峰值 {peak:.3f} MB"


def roadmap_view(sessions, root, profiles, day, stats, plan=None, picks=None):
    plan = plan or load_plan(root)
    picks = recommend(sessions, day, plan) if picks is None else picks
    primary = picks[0][0] if picks else None
    sessions_by_problem = {}
    for session in sessions:
        sessions_by_problem.setdefault(session["problem"], []).append(session)

    first_round_solved_ids = {pid for pid, profile in profiles.items() if profile["ever_solved"]}
    first_round_complete = plan_progress(plan, profiles) == len(plan.ids)

    problems_by_topic = {topic: [] for topic in TOPICS}
    reviewed_attempts = []
    all_attempts = []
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
        due = bool(first_round_complete and pid in plan.ids and profile and profile["due"] <= day)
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
        follow_up = bool(latest_session and latest_session.get("follow_up"))
        if follow_up:
            active = True
            queue_state = "in-progress"
        elif not rounds:
            queue_state = "not-started"
        elif latest_attempt is None:
            queue_state = "in-progress"
        elif latest_attempt["review"]:
            queue_state = (
                "solved" if latest_attempt["review"]["solved"] else "reviewed-unresolved"
            )
        elif latest_attempt["status"] == "successful":
            queue_state = "awaiting-review"
        elif latest_attempt["status"] == "failed":
            queue_state = "needs-revision"
        else:
            queue_state = "awaiting-test"
        if not rounds:
            state, state_label = "not-started", "未开始"
        elif solved:
            state, state_label = "solved", "已解"
            queue_label = {
                "in-progress": "新轮进行中",
                "awaiting-test": "本轮待测试",
                "awaiting-review": "本轮待评审",
                "needs-revision": "本轮待修正",
                "reviewed-unresolved": "本轮待巩固",
            }.get(queue_state)
            if queue_label:
                state_label += " · 优化中" if follow_up else f" · {queue_label}"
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
        total_minutes += sum(
            session["versions"][-1]["minutes"]
            for session in rounds
            if session["versions"]
        )
        latest_review = next(
            (attempt["review"] for _, attempt in reversed(attempts) if attempt["review"]),
            None,
        )
        first_round_session = next(
            (session for session in rounds if session["folder"].name == "r01"),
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
            practice_url(target.relative_to(root))
            if target.is_file()
            else url(problem)
        )
        if profile:
            first = profile["first"]
            proof = "最近独立首过" if first["independent"] and first["review"]["solved"] else "独立首过待验证"
            if profile["streak"] >= 2:
                proof = f'连续 {profile["streak"]} 轮独立达标'
        else:
            proof = "待建立首稿证据"
        row = {
            "evidence": proof,
            "id": pid,
            "topic": problem["topic"],
            "difficulty": problem["difficulty"],
            "title": problem["title"],
            "title_zh": problem["title_zh"],
            "href": href,
            "state": state,
            "queue_state": queue_state,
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
            "follow_up": follow_up,
            "first_round_day": first_round_session["day"] if first_round_session else None,
            "last_submission": last_submission,
        }
        problems_by_topic[problem["topic"]].append(row)

    topic_sections = []
    mastery_cards = []
    topic_route = []
    for topic_position, topic in enumerate(TOPICS, start=1):
        items = problems_by_topic[topic]
        solved = sum(item["solved"] for item in items)
        started = sum(item["started"] for item in items)
        active = sum(item["active"] for item in items)
        work_count = sum(
            item["queue_state"] in {
                "in-progress",
                "awaiting-test",
                "awaiting-review",
                "needs-revision",
                "reviewed-unresolved",
            }
            for item in items
        )
        due = sum(item["due"] for item in items)
        evidence = stats[topic]
        if evidence["count"] == 0:
            evidence_label = "待建立评审样本"
        elif evidence["mastered"]:
            evidence_label = f'间隔复习保持 {evidence["mastered"]} 题'
        else:
            evidence_label = "已有评审 · 待间隔复习验证"
        score_text = (
            f'{evidence["score"]}/100 最近首稿均分 · {evidence["count"]} 题样本'
            if evidence["score"] is not None
            else "暂无评审分数"
        )
        next_item = next((item for item in items if item["id"] == primary), None)
        if next_item is None:
            next_item = next((item for item in items if item["active"]), None)
        if next_item is None:
            next_item = next((item for item in items if item["queue_state"] == "reviewed-unresolved"), None)
        if next_item is None:
            next_item = next((item for item in items if not item["solved"] and item["started"]), None)
        if next_item is None:
            next_item = next((item for item in items if not item["solved"]), None)
        next_summary = (
            f'继续：#{next_item["id"]} {escape(next_item["title"])}'
            if next_item and next_item["started"]
            else f'下一题：#{next_item["id"]} {escape(next_item["title"])}'
            if next_item
            else "本 Topic 已完成"
        )
        first_round_count = sum(item["id"] in first_round_solved_ids for item in items)
        if primary and CATALOG[primary]["topic"] == topic:
            route_class, route_text = "route-next", "当前 Topic"
        elif first_round_count == len(items):
            route_class, route_text = "route-done", "完成"
        elif first_round_count:
            route_class, route_text = "route-progressing", "已开始"
        else:
            route_class, route_text = "route-later", "后续"
        route_percent = round(100 * first_round_count / len(items)) if items else 0
        topic_route.append(
            f'<button type="button" id="topic-tab-{topic_position}" role="tab" '
            f'aria-controls="topic-tree-{topic_position}" aria-selected="false" '
            f'data-topic-target="topic-tree-{topic_position}" '
            f'class="mastery-route-item {route_class}">'
            f'<span>{topic_position:02}</span><strong>{escape(topic)}</strong>'
            f'<small>{first_round_count}/{len(items)} 首轮 · {route_text}</small>'
            f'<span class="route-progress" aria-hidden="true"><i style="width:{route_percent}%"></i></span></button>'
        )
        inline_items = []
        for item_position, item in enumerate(items, start=1):
            review = item["latest_review"]
            score = score_label(review) if review else "待评审"
            next_review = item["due_label"]
            if item["active"]:
                status_class, status_text = "active", "本轮进行中"
            elif item["queue_state"] == "reviewed-unresolved":
                status_class, status_text = "active", "待巩固"
            elif item["solved"]:
                status_class, status_text = "solved", "已解"
            elif item is next_item:
                status_class, status_text = "next", "下一步"
            else:
                status_class, status_text = "todo", "待做"
            inline_items.append(
                f'<li class="mastery-problem tree-{status_class}" data-filter-row '
                f'data-topic="{escape(item["topic"], quote=True)}" '
                f'data-difficulty="{escape(item["difficulty"], quote=True)}" '
                f'data-status="{escape(item["state"], quote=True)}" '
                f'data-queue-state="{escape(item["queue_state"], quote=True)}" '
                f'data-due="{str(item["due"]).lower()}" '
                f'data-search="{escape(str(item["id"]) + " " + item["title"] + " " + item["title_zh"], quote=True)}">'
                f'<a href="{escape(url(CATALOG[item["id"]]), quote=True)}">'
                f'{item_position:02}/{len(items):02} · #{item["id"]} {escape(item["title"])}</a>'
                f'<span class="tree-state">{status_text}</span>{difficulty_badge(item["difficulty"])}'
                f'<span>{escape(item["state_label"])} · {item["attempt_count"]} 次尝试 · {escape(score)}</span>'
                f'<span class="muted">{escape(item["evidence"])}</span>'
                f'<span class="muted">首轮记录：{escape(item["first_round_day"] or "尚未开始")} · '
                f'下次复习：{escape(next_review)}</span></li>'
            )
        mastery_cards.append(
            f'<details class="mastery-card {route_class}" id="topic-tree-{topic_position}" '
            f'role="tabpanel" aria-labelledby="topic-tab-{topic_position}" data-topic-tree>'
            f'<summary class="mastery-card-summary">'
            f'<div class="mastery-card-heading"><h3><span class="topic-route-number">{topic_position:02}</span>'
            f'{escape(topic)}</h3>'
            f'<span>{solved}/{len(items)} 已解</span></div>'
            f'<progress value="{solved}" max="{len(items)}" '
            f'aria-label="{escape(topic, quote=True)} 已解 {solved}/{len(items)}"></progress>'
            f'<div class="mastery-next"><span>下一步</span><strong>{next_summary}</strong></div>'
            f'<span class="muted mastery-evidence">{escape(evidence_label)} · {escape(score_text)}</span>'
            f'<span class="mastery-expand">展开 {len(items)} 道题</span></summary>'
            f'<ul class="mastery-problems">{"".join(inline_items)}</ul></details>'
        )
        expanded = " open" if active else ""
        topic_sections.append(
            f'<details class="topic-group" data-topic-group="{escape(topic, quote=True)}"'
            f' data-active="{str(bool(active)).lower()}"{expanded}>'
            "<summary>"
            f'<span class="topic-name">{escape(topic)}</span>'
            f'<span class="topic-count">{solved}/{len(items)} 已解 · {started} 已开始'
            f' · {work_count} 待完成 · {due} 到期</span>'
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
    first_round_solved = len(first_round_solved_ids)
    started = sum(bool(items) for items in sessions_by_problem.values())
    active = sum(
        item["active"]
        for items in problems_by_topic.values()
        for item in items
    )
    in_progress = sum(
        item["queue_state"] == "in-progress"
        for items in problems_by_topic.values()
        for item in items
    )
    tested = sum(attempt["latest_run"] is not None for _, _, attempt in all_attempts)
    passed = sum(attempt["status"] == "successful" for _, _, attempt in all_attempts)
    due = sum(item["due"] for items in problems_by_topic.values() for item in items)
    summary = (
        '<div class="metric-grid">'
        f'<article class="metric"><h3>全库已解</h3><strong>{first_round_solved}/{total}</strong>'
        f'<span>未开始 {total - started} 题</span></article>'
        f'<article class="metric"><h3>当前在做</h3><strong>{in_progress}</strong>'
        f'<span>已开始 {started} 题</span></article>'
        f'<article class="metric"><h3>累计提交</h3><strong>{len(all_attempts)}</strong>'
        f'<span>已评审 {len(reviewed_attempts)} 次</span></article>'
        f'<article class="metric"><h3>累计用时</h3><strong>{total_minutes} 分钟</strong>'
        f'<span>共 {len(sessions)} 轮练习</span></article>'
        "</div>"
    )
    roadmap = (
        '<details class="panel dashboard-detail" id="roadmap" data-scope-total="'
        f'{total}" data-solved="{solved}">'
        f'<summary><h2>完整题库与路线图</h2><span>{solved}/{total} 已解 · '
        f'{started} 已开始 · {str(due) + " 题待复习" if first_round_complete else "首轮后复习"}</span></summary>'
        '<p class="muted">搜索题号或中英文题名，按模块、难度、状态筛选。'
        '“已解”需本地测试全通过并完成评审，不代表 LeetCode 在线 AC。</p>'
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
        + "</div></details>"
    )
    mastery = (
        '<details class="panel dashboard-detail" id="mastery">'
        '<summary><h2>模块掌握</h2><span>按模块查看题目与下一步</span></summary>'
        '<div class="mastery-legend"><span class="legend-solved">已解</span>'
        '<span class="legend-active">进行中</span><span class="legend-next">下一步</span>'
        '<span class="legend-todo">待做</span></div>'
        '<div class="mastery-route" role="tablist" aria-label="首轮 Topic 顺序">'
        + "".join(topic_route)
        + '</div>'
        '<div class="mastery-grid">' + "".join(mastery_cards) + "</div></details>"
    )
    state_counts = {
        state: sum(
            item["queue_state"] == state
            for items in problems_by_topic.values()
            for item in items
        )
        for state in (
            "in-progress",
            "awaiting-test",
            "awaiting-review",
            "needs-revision",
            "reviewed-unresolved",
        )
    }
    workflow = (
        '<div class="workflow-strip" aria-label="当前练习步骤">'
        + "".join(
            f'<div><strong>{count}</strong><span>{label}</span></div>'
            for count, label in (
                (in_progress, "进行中"),
                (state_counts["awaiting-test"], "待测试"),
                (state_counts["awaiting-review"], "待评审"),
                (state_counts["needs-revision"], "待修正"),
                (state_counts["reviewed-unresolved"], "待巩固"),
                (due, "到期复习" if first_round_complete else "首轮后复习"),
            )
        )
        + "</div>"
    )
    metrics = {
        "summary": summary,
        "workflow": workflow,
        "roadmap": roadmap,
        "mastery": mastery,
        "problems": {
            item["id"]: item
            for items in problems_by_topic.values()
            for item in items
        },
        "dimensions": reviewed_attempts,
        "counts": {
            "solved": solved,
            "first_round_solved": first_round_solved,
            "total": total,
            "started": started,
            "active": active,
            "tested": tested,
            "passed": passed,
            "due": due,
            "states": state_counts,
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
        f' data-status="{item["state"]}" data-queue-state="{item["queue_state"]}"'
        f' data-due="{str(item["due"]).lower()}"'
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
        values = [
            session["versions"][0]["review"]["scores"][key]
            for session in sessions if session["versions"] and session["versions"][0]["review"]
        ]
        value = f"{mean(values):.1f}/4" if values else "—"
        average_cards.append(
            f'<article class="dimension"><h3>{label}</h3><strong>{value}</strong>'
            f'<span>n={len(values)} 轮首稿</span></article>'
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
            report = session["folder"] / "report.md"
            report_link = ""
            if report.is_file():
                report_link = (
                    f' · <a href="{escape(practice_url(report.relative_to(root), "#" + attempt["name"]), quote=True)}">'
                    "评审</a>"
                )
            run = attempt["latest_run"]
            test_text = test_summary(attempt) if run else "待测试"
            benchmark_text = _benchmark_summary(attempt)
            state_label = SUBMISSION_LABELS[attempt["status"]]
            if review:
                state_label = "已解" if review["solved"] else "已评审"
            review_score = score_label(review) if review else "待评审"
            complexity = (
                f'{review["time_complexity"]} / {review["space_complexity"]}'
                if review
                else "待评审"
            )
            benchmark_html = (
                f'<span class="muted">{escape(benchmark_text)}</span>'
                if benchmark_text else ""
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
                f'<span class="muted">{history_link(session, attempt)}</span></td>'
                f'<td>{attempt["minutes"]} 分</td>'
                f'<td>{escape(test_text)}<span class="muted">{escape(state_label)}</span>'
                f'{benchmark_html}</td>'
                f'<td>{escape(review_score)}<span class="muted">'
                f'{escape(_review_dimensions(review))}</span>'
                '</td>'
                f'<td>{attempt["hints"]}</td><td>{escape(complexity)}</td>'
                f'<td><a href="{escape(practice_url((directory / "solution.py").relative_to(root)), quote=True)}">代码</a>{report_link}</td></tr>'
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
        '<details class="panel dashboard-detail" id="performance">'
        f'<summary><h2>答题表现与评分明细</h2><span>{len(reviewed_attempts)} 份评审 · '
        f'{len(attempt_rows)} 次提交</span></summary>'
        '<p class="muted">五项维度按每轮首稿统计，趋势图包含改稿。用时为轮内累计。'
        "测试通过只代表本地回归测试结果。</p>"
        '<div class="dimension-grid">'
        + "".join(average_cards)
        + "</div>"
        + trend_chart
        + '<details class="attempt-details">'
        f'<summary>全部提交快照 · {len(attempt_rows)} 次</summary>'
        + tracker
        + "</details></details>"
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
        '<div class="table-wrap"><table class="activity-table">'
        "<thead><tr><th scope=\"col\">日期</th><th scope=\"col\">全通过快照</th>"
        "<th scope=\"col\">未全通过快照</th><th scope=\"col\">提交合计</th></tr></thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def calendar_view(sessions, day, extra=""):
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
    first_date = min(dates, default=day.isoformat())
    return f"""<section class="panel" id="calendar" data-current-date="{day.isoformat()}" data-first-date="{first_date}">
  <div class="calendar-heading">
    <div><h2>练习日历</h2><p class="muted">选择日期查看题目、用时和提交记录</p></div>
    <div class="calendar-year-controls" aria-label="选择年份">
      <button type="button" id="calendar-year-prev" aria-label="上一年">‹</button>
      <h3 id="calendar-year" aria-live="polite"></h3>
      <button type="button" id="calendar-year-next" aria-label="下一年">›</button>
      <button type="button" id="calendar-all-time" aria-pressed="false">全部时段</button>
    </div>
  </div>
  <div class="calendar-stats" aria-live="polite">
    <div class="calendar-stat"><strong id="calendar-active-days">0</strong><span>打卡天数</span></div>
    <div class="calendar-stat"><strong id="calendar-question-total">0</strong><span>练习题数</span></div>
    <div class="calendar-stat"><strong id="calendar-minute-total">0</strong><span>记录分钟</span></div>
    <div class="calendar-stat"><strong id="calendar-submission-total">0</strong><span>提交次数</span></div>
  </div>
  <div class="calendar-chart-shell">
    <div class="calendar-chart-heading">
      <div><strong>全年练习</strong><span>每格代表一天，选择日期查看详情</span></div>
      <div class="calendar-legend" aria-label="每天练习题数图例">
        <span>0</span><i data-level="0"></i><i data-level="1"></i><i data-level="2"></i>
        <i data-level="3"></i><i data-level="4"></i><span>4+</span>
      </div>
    </div>
    <div id="calendar-months" class="calendar-months" aria-label="全年月历"></div>
  </div>
  <div id="calendar-day-detail" class="calendar-day-detail" aria-live="polite"></div>
  {extra}
  <script id="calendar-data" type="application/json">{payload}</script>
</section>"""


def render(root: Path, day):
    from .journal import history

    sessions = history(root, day)
    profiles = summarize(sessions)
    stats = topic_stats(profiles)
    plan = load_plan(root)
    complete = plan_progress(plan, profiles) == len(plan.ids)
    picks = recommend(sessions, day, plan)
    due = [pid for pid in due_ids(profiles, day) if pid in plan.ids] if complete else []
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
    progress = roadmap_view(sessions, root, profiles, day, stats, plan, picks)
    if picks:
        primary_id, primary_reason = picks[0]
        primary = progress["problems"][primary_id]
        primary_href = escape(primary["href"], quote=True)
        primary_title = escape(problem_label(primary_id))
        if primary_reason == "到期复习 · 从空白重做":
            acceptance = "从空白开始，独立重做；通过本地测试并完成评审。"
            primary_href = url(CATALOG[primary_id])
        elif primary["follow_up"]:
            acceptance = "已有通过版本。沿用上次提示继续优化，比较两版的时间与空间。也可以告诉教练「本题收尾」。"
        elif primary["queue_state"] == "solved":
            acceptance = "这道题已通过。复述成立条件，再用一个反例说明方法的适用范围。"
        else:
            acceptance = {
                "in-progress": "继续当前草稿，说明不变量和测试思路，再保存提交。",
                "awaiting-test": "运行当前快照的本地测试；失败时先修正再提交。",
                "awaiting-review": "当前快照已通过本地测试，下一步完成评审。",
                "needs-revision": "查看失败用例，修正边界后重新测试。",
                "reviewed-unresolved": "按最近评审的下一步修改，再验证相关边界。",
                "solved": "独立完成新题，保存提交并通过本地测试与评审。",
            }.get(primary["queue_state"], "先独立说明思路，再作答、测试并完成评审。")
        if len(picks) > 1:
            optional_id, optional_reason = picks[1]
            optional_problem = progress["problems"][optional_id]
            optional_href = (
                url(CATALOG[optional_id]) if optional_reason.startswith("到期复习")
                else optional_problem["href"]
            )
            optional = (
                '<details class="optional-pick"><summary>可选下一题</summary>'
                f'<a href="{escape(optional_href, quote=True)}">'
                f'{escape(problem_label(optional_id))}</a>'
                f'<span class="muted">{escape(optional_reason)} · '
                f'{escape(optional_problem["topic"])}</span></details>'
            )
        else:
            optional = '<p class="optional-pick">今天先专注这一题即可。</p>'
        today = (
            '<section class="focus-card"><div class="focus-kicker">今日主练</div>'
            f'<a class="focus-title" href="{primary_href}">{primary_title}</a>'
            f'<span class="focus-reason">{escape(primary_reason)} · {escape(primary["topic"])}</span>'
            f'<p>{acceptance}</p><a class="open-problem" href="{url(CATALOG[primary_id])}">打开题目 ↗</a>'
            f'{optional}</section>'
        )
    else:
        today = '<p class="empty">计划已完成，暂无到期复习。可以展开复盘与迁移，选一道题口述。</p>'
    accepted = accepted_attempts_view(sessions, root, progress["problems"])
    due_items = "".join(
        f'<li><a href="{escape(url(CATALOG[pid]), quote=True)}">'
        f'{escape(problem_label(pid))}</a><span class="muted">'
        f'到期日 {profiles[pid]["due"].isoformat()}</span></li>'
        for pid in due[:3]
    )
    more_due = "".join(
        f'<li><a href="{escape(url(CATALOG[pid]), quote=True)}">'
        f'{escape(problem_label(pid))}</a><span class="muted">'
        f'到期日 {profiles[pid]["due"].isoformat()}</span></li>'
        for pid in due[3:]
    )
    due_section = (
        f'<p class="muted">共 {len(due)} 题到期，优先显示最早的 3 题。</p>'
        f'<ul class="due-list">{due_items}</ul>'
        + (
            f'<details class="more-due"><summary>其余 {len(due) - 3} 题</summary>'
            f'<ul class="due-list">{more_due}</ul></details>'
            if more_due
            else ""
        )
        if due_items
        else '<p class="empty">目前没有到期复习。</p>'
    )
    performance = performance_view(sessions, root, progress["problems"])
    accepted_count = sum(
        attempt["status"] == "successful"
        for session in sessions
        for attempt in session["versions"]
    )
    accepted_panel = f"""<details class="dashboard-detail nested-panel" id="accepted">
  <summary><h2>对比已通过解法</h2><span>{accepted_count} 个通过版本</span></summary>
  <p class="muted">仅展示最近一次本地回归测试全部通过的快照，不代表 LeetCode 在线判题结果。</p>
  {accepted}
</details>"""
    activity_panel = f"""<details class="dashboard-detail nested-panel" id="activity">
  <summary><h2>近七天练习节奏</h2><span>成功和失败提交按天统计</span></summary>
  {activity_view(dates, totals, failed_totals)}
</details>"""
    log_panel = f"""<details class="dashboard-detail nested-panel" id="log">
  <summary><h2>每日练习记录</h2><span>{len(sessions)} 个练习回合</span></summary>
  <div class="calendar-controls" hidden>
    <label for="practice-date">日期</label>
    <input id="practice-date" type="date">
    <button type="button" id="practice-today">今天</button>
  </div>
  <p id="practice-empty" class="empty" role="status" hidden>当天没有开题或提交。</p>
  <ul id="practice-entries" class="entries">{entries}</ul>
</details>"""
    body = f"""<div class="dashboard-layout">
<nav class="section-nav" aria-label="Dashboard 快速导航">
  <div class="nav-brand"><span class="nav-mark">LC</span><span>学习面板<small>PROGRESS</small></span></div>
  <span class="nav-group-label">训练</span>
  <a href="#today">今日安排</a><a href="#overview">整体进度</a><a href="#history">答题详情</a>
  <a href="#calendar">练习日历</a><a href="#roadmap">题库路线图</a>
  <span class="nav-group-label">复盘</span>
  <a href="#coach">教练诊断</a><a href="#recall">复盘与迁移</a>
  <a href="#mastery">模块掌握</a><a href="#performance">表现分析</a>
  <a href="#official-tools">LeetCode 入口</a>
</nav>
<div class="dashboard-content">
<header class="dashboard-header">
  <h1>算法训练手记</h1>
  <time datetime="{day.isoformat()}">{day.isoformat()}</time>
</header>
<section class="panel" id="today">
  <div class="today-grid">{today}{plan_view(plan, sessions, day, profiles, picks, progress["problems"])}</div>
</section>
<section class="panel" id="overview">
  <h2>整体进度</h2>
  {progress["summary"]}
  <details class="queue"><summary>本轮练习队列</summary>
  {progress["workflow"]}
  <p class="muted">{f"到期复习 {len(due)} 题。" if complete else f"当前计划还有 {len(plan.ids) - plan_progress(plan, profiles)} 题未解。全部通过后再安排复习。"}</p>
  </details>
{f'  <h3 class="subheading">到期复习</h3>{due_section}' if due_items else ''}
</section>
<section class="panel" id="history">
  <div class="section-heading"><h2>答题详情</h2>
    <span id="history-count" role="status">共 {len({s["problem"] for s in sessions})} 题</span></div>
  {problem_history_view(sessions, root)}
  {accepted_panel}
</section>
{calendar_view(sessions, day, activity_panel + log_panel)}
{progress["roadmap"]}
{coaching_view(sessions, root, plan, profiles)}
{review_view(sessions, root)}
{progress["mastery"]}
{performance}
<details class="panel dashboard-detail" id="official-tools">
  <summary><h2>LeetCode 官方入口</h2><span>在线 AC、提交、题单与竞赛</span></summary>
  <div class="official-links">
    <a href="https://leetcode.com/problemset/">题库</a>
    <a href="https://leetcode.com/studyplan/">Study Plans</a>
    <a href="https://leetcode.com/contest/">竞赛</a>
    <a href="https://leetcode.com/discuss/">讨论区</a>
    <a href="https://leetcode.com/submissions/">在线提交记录</a>
  </div>
  <p class="muted">在线 AC、排名和竞赛 Rating 由 LeetCode 管理；本面板记录本地练习与教练评审。</p>
</details>

</div></div>"""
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
