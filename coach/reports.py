from datetime import timedelta
from html import escape
from pathlib import Path
from statistics import mean
from string import Template
from urllib.parse import quote

from .catalog import CATALOG, DATA, TOPICS, url
from .journal import SUBMISSION_LABELS, assistance, attempt_label, test_summary, write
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


def card(title, value):
    return f'<div class="stat"><span>{title}</span><strong>{value}</strong></div>'


def problem_label(pid):
    problem = CATALOG[pid]
    return f"#{pid} {problem['title']} · {problem['difficulty']}"


def practice_results(sessions, root):
    problems = {}
    for session in sessions:
        problems.setdefault(session["problem"], []).append(session)
    rows = []
    for pid, rounds in reversed(list(problems.items())):
        folder = rounds[-1]["folder"].parent
        overview = folder / "README.md"
        title = escape(problem_label(pid))
        if overview.is_file():
            title = f'<a href="../{quote(overview.relative_to(root).as_posix())}">{title}</a>'
        attempts = [(s, a) for s in rounds for a in s["versions"]]
        label, detail, score = "未提交", "—", "—"
        status = "pending"
        if attempts:
            _, (session, attempt) = max(
                enumerate(attempts),
                key=lambda item: (
                    item[1][1].get("submitted_on", item[1][0]["day"]),
                    item[1][1].get("submitted_at", ""),
                    item[0],
                ),
            )
            status = attempt["status"]
            label = SUBMISSION_LABELS[status]
            detail = "查看尝试" if status == "pending" else escape(test_summary(attempt))
            if attempt["review"]:
                score = score_label(attempt["review"])
            report = session["folder"] / "report.md"
            if report.is_file():
                href = quote(report.relative_to(root).as_posix())
                detail = f'<a href="../{href}#{attempt["name"]}">{detail}</a>'
            elif status == "pending":
                detail = "—"
        rows.append(
            f'<li><strong>{title}</strong><span class="result-status {status}">{label}</span>'
            f'<span>{detail}</span><span>{score}</span></li>'
        )
    if not rows:
        return ""
    return (
        '<section id="results" class="panel practice-results"><h2>各题最近结果</h2>'
        f'<ul>{"".join(rows)}</ul></section>'
    )


def focus_panel(picks):
    if not picks:
        return '<article class="focus"><h3>今日没有待练题目</h3><p>到复习日后会出现新的重做安排。</p></article>'
    pid, reason = picks[0]
    p = CATALOG[pid]
    redo = " --redo" if reason == "到期复习 · 从空白重做" else ""
    more = ""
    if len(picks) > 1:
        other, why = picks[1]
        more = f'<p>第二题 · <a style="color:inherit" href="{url(CATALOG[other])}">{escape(problem_label(other))}</a> · {why}</p>'
    return f'''<article class="focus"><span class="eyebrow">今日训练 / {reason}</span>
<h3>{escape(p["title"])}</h3><p>#{pid:04}　{p["difficulty"]}　·　{p["topic"]}</p>
<div class="actions"><a class="cta" href="{url(p)}">打开题目 ↗</a></div>
<details><summary>作答入口与约束</summary><p>{escape(p["constraints"])}</p>
<p><code>python -m coach start {pid}{redo}</code></p></details>{more}</article>'''


def roadmap(profiles, stats, due, sessions):
    started = {s["problem"] for s in sessions}
    groups = []
    for topic, st in stats.items():
        items = []
        for pid, p in CATALOG.items():
            if p["topic"] != topic:
                continue
            if pid in due:
                status = "到期复习"
            elif pid in profiles:
                status = "已巩固" if profiles[pid]["streak"] >= 2 else "巩固中"
            else:
                status = "已开始" if pid in started else "待探索"
            items.append(
                f'<li data-status="{status}"><a href="{url(p)}">#{pid} {escape(p["title"])}</a><small>{p["difficulty"]} · {status}</small></li>'
            )
        score = "尚无评分" if st["score"] is None else f"首稿均分 {st['score']}"
        groups.append(
            f'<details class="topic" data-topic="{topic}"><summary>{topic}<small>已评 {st["count"]}/{st["total"]}　·　已巩固 {st["mastered"]}　·　{score}</small></summary><ul>{"".join(items)}</ul></details>'
        )
    options = "".join(
        f"<option>{s}</option>" for s in ("待探索", "已开始", "到期复习", "巩固中", "已巩固")
    )
    return f"""<section id="map"><div class="section-title"><h2>能力地图</h2><span class="muted">{len(TOPICS)} 个方向 · {len(CATALOG)} 道题</span></div>
<div class="filters"><div><label for="query">查找</label> <input id="query" type="search" placeholder="题号、英文题名或方向"></div>
<div><label for="status">状态</label> <select id="status"><option value="">全部</option>{options}</select></div><span id="found" role="status"></span></div>
<div class="topics">{"".join(groups)}</div></section>"""


def journal_view(sessions, root, profiles):
    entries, mistakes = [], ["# 成长档案", ""]
    for s in reversed(sessions):
        pid = s["problem"]
        problem = CATALOG[pid]
        title = problem_label(pid)
        mode = "模拟面试" if s["mode"] == "mock" else "日常练习"
        rounds = profiles.get(pid, {}).get("rounds", [])
        previous = [r for r in rounds if r["day"] < s["day"]]
        versions = reviewed(s)
        result = "等待提交" if not s["versions"] else "等待评审"
        delta = ""
        if versions:
            first, last = versions[0]["review"], versions[-1]["review"]
            result = f"复习基准 · 首稿 {first['score']} → 当前 {last['score']} 分"
            if previous:
                prev = reviewed(previous[-1])[0]["review"]["score"]
                delta = f" · 跨轮首稿 {first['score'] - prev:+d} 分"
            if not s["versions"][-1]["review"]:
                result += " · 有待评提交"
        blocks = []
        for event in assistance(s["folder"]):
            label = "提示" if event["kind"] == "hint" else "查阅"
            blocks.append(f"<p>{label} · {escape(event['text'])}</p>")
        for v in s["versions"]:
            r = v["review"]
            submitted_on = v.get("submitted_on") or ""
            submitted = submitted_on or "提交日期未记录"
            status = SUBMISSION_LABELS[v["status"]]
            label = attempt_label(v)
            rel = (s["folder"] / v["directory"] / "solution.py").relative_to(root)
            report = (s["folder"] / "report.md").relative_to(root)
            report_link = (
                f'<a href="../{report}#{v["name"]}">测试与评审</a> · ' if (root / report).is_file() else ""
            )
            independence = "独立首稿" if v["independent"] else "有辅助或反馈"
            blocks.append(
                f'<div class="version" data-submitted-on="{escape(submitted_on)}">'
                f'<h3>{label} · {submitted} · {v["minutes"]} 分钟</h3><p>{status} · {independence} · {v["hints"]} 次提示 · {report_link}<a href="../{rel}">代码快照</a></p>'
            )
            if r:
                blocks.append(
                    f"<p>{score_label(r)} · 复习基准 {r['quality']} → {r['score']}</p><dl>"
                )
                scores = r["scores"]
                blocks.append(
                    f"<dt>五项评分 / 4</dt><dd>正确 {scores['correctness']} · 效率 {scores['efficiency']} · Python {scores['python']} · 表达 {scores['communication']} · 测试 {scores['testing']}</dd>"
                )
                if (root / rel.parent / "approach.md").exists():
                    blocks.append(
                        f'<dt>原始思路</dt><dd><a href="../{rel.parent}/approach.md">查看当时的解释</a></dd>'
                    )
                for k, label in LABELS.items():
                    blocks.append(f"<dt>{label}</dt><dd>{escape(r[k])}</dd>")
                blocks.append("</dl>")
                mistakes.extend(
                    [
                        f"## {submitted} · {title} · {s['folder'].name}/{label}",
                        "",
                        f"- 失误记录　{r['mistake']}",
                        f"- 下次改动　{r['next_change']}",
                        f"- Python 笔记　{r['python_lesson']}",
                        f"- [原始代码](../{rel})",
                        "",
                    ]
                )
            else:
                blocks.append("<p>已保存，等待教练评审。</p>")
            blocks.append("</div>")
        if s["versions"]:
            links = f'<a href="{problem["doocs"]}">Doocs 多语言参考</a>'
            links += (
                f' · <a href="{problem["endless"]}">灵茶精选</a>'
                if problem["endless"]
                else " · 灵茶精选索引未收录"
            )
            blocks.append(f"<p>{links}</p>")
        if not blocks:
            draft = quote((s["folder"] / "work.py").relative_to(root).as_posix())
            blocks.append(f'<p><a href="../{draft}">打开作答</a></p>')
        entries.append(
            f'<details class="entry" data-started-on="{s["day"]}"><summary>{escape(title)}<small>{s["folder"].name} · {s["day"]} 开始 · {mode} · {result}{delta}</small></summary><div class="versions">{"".join(blocks)}</div></details>'
        )
    if len(mistakes) == 2:
        mistakes.append("第一次评审后，这里会出现你的失误、下一步和 Python 笔记。")
    empty = (
        '<p class="panel">完成第一轮后，在这里展开每次提交，查看代码、反馈和下一次重做的变化。</p>'
    )
    return "".join(entries) or empty, "\n".join(mistakes) + "\n"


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
    queue = "".join(
        f"<li>{escape(problem_label(pid))} · {p['due']}</li>"
        for pid, p in sorted(profiles.items(), key=lambda item: item[1]["due"])
    )
    queue = f"<ul>{queue}</ul>" if queue else "<p>首次评审后生成复习日期。</p>"
    dates = [day - timedelta(days=i) for i in reversed(range(7))]
    versions = [v for s in sessions for v in s["versions"]]
    successful = [v.get("submitted_on") for v in versions if v["status"] == "successful"]
    failures = [v.get("submitted_on") for v in versions if v["status"] == "failed"]
    totals = [successful.count(d.isoformat()) for d in dates]
    failed_totals = [failures.count(d.isoformat()) for d in dates]
    week = "".join(
        f'<div class="day"><b>{n}</b><div class="track" aria-hidden="true"><i style="height:{n / max(1, *totals):.0%}"></i></div><span>{d:%m/%d}</span></div>'
        for d, n in zip(dates, totals, strict=True)
    )
    entries, mistakes = journal_view(sessions, root, profiles)
    latest_results = practice_results(sessions, root)
    confidence = "—" if score is None else str(score)
    body = f"""<div class="intro"><h1>练习手记</h1><span class="date">{day:%Y.%m.%d}</span></div>
{latest_results}
<section id="today" class="hero" aria-label="今日练习与评分">{focus_panel(picks)}
<article class="confidence"><h2>面试准备度</h2><div class="big">{confidence}<small> / 100</small></div>
<p>{"完成第一次评审后建立基线。" if score is None else f"基于 {len(rounds)} 轮练习、{len(profiles)} 道题。"}</p>
<details><summary>评分依据</summary><p>已练方向首稿占 45%，方向覆盖占 20%，跨日独立巩固占 20%，45 分钟内独立达标的中高难度模拟题占 15%（3 道计满）。</p></details></article></section>
<div class="stats">{card("累计解出", len(solved))}{card("独立解出率", independent)}{card("平均首稿用时", avg)}{card("到期复习", len(due))}</div>
<div class="section-title"><h2>训练节奏</h2><span class="muted">已解 Easy / Medium / Hard　{distribution}</span></div>
<div class="cols"><article class="panel"><h3>近七天 · {sum(totals)} 次成功提交 · {sum(failed_totals)} 次失败尝试</h3><div class="week">{week}</div></article>
<article class="panel"><h3>复习日历</h3><p>{escape(due_text)}</p><details><summary>查看全部复习日期</summary>{queue}</details>
<p class="muted">已练方向中首稿最低　{weak_text}</p></article></div>
{roadmap(profiles, stats, due, sessions)}<section id="log"><div class="section-title"><h2>成长档案</h2><span class="muted">{len(sessions)} 轮记录</span></div>
<div class="filters log-filters" hidden>
  <div><label for="practice-date">练习日历</label><input id="practice-date" type="date"></div>
  <button type="button" id="practice-today">今天</button>
  <button type="button" id="practice-all">全部日期</button>
  <span id="practice-date-status" role="status"></span>
</div>
<div id="practice-entries">{entries}</div></section>"""
    out = root / "progress"
    write(
        out / "index.html",
        Template((DATA / "page.html").read_text("utf-8")).substitute(
            body=body, result_nav='<a href="#results">各题结果</a>' if latest_results else ""
        ),
    )
    write(out / "growth.md", mistakes.rstrip() + "\n")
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
