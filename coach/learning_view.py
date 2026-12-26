"""Single-page plan, first-attempt diagnostics and evidence-backed review cards."""

from html import escape
from urllib.parse import quote

from .catalog import CATALOG, url
from .insights import DIMENSIONS, LESSONS, diagnosis, encounters, evidence, hint_state
from .plan import plan_progress, week_days
from .scoring import COACHING, score_label


def ratio(count, total):
    return f"{count}/{total}" if total else "待验证"


def plan_view(plan, sessions, day, profiles, picks, problems):
    completed = plan_progress(plan, profiles)
    days = week_days(sessions, plan, day)
    marks = "".join(
        f'<span class="{"logged" if submitted else ""}" '
        f'aria-label="周{label}{"已提交" if submitted else "无提交"}"'
        + (' aria-current="date"' if i == day.weekday() else "")
        + f'>{label}{"✓" if submitted else ""}</span>'
        for i, (label, submitted) in enumerate(zip("一二三四五六日", days, strict=True))
    )
    stages = "".join(
        f'<li><strong>{name} · {minutes} 分</strong><span>{text}</span></li>'
        for name, minutes, text in plan.stages
    )
    list_view = ""
    if plan.problems:
        links = "".join(
            f'<li><a href="{escape(problems[pid]["href"])}">#{pid} {escape(CATALOG[pid]["title"])}</a>'
            f' · {escape(problems[pid]["state_label"])}</li>'
            for pid in plan.ids
        )
        list_view = f'<details><summary>我的题单 · {len(plan.ids)} 题</summary><ol>{links}</ol></details>'
    focus = ""
    if picks:
        pid = picks[0][0]
        current = next((s for s in reversed(sessions) if s["problem"] == pid), None)
        hints, step = hint_state(None if picks[0][1].startswith("到期复习") else current)
        focus = (
            f'<p class="hint-meter">已用提示 {hints}/3 · '
            + (f'需要时向教练要第 {hints + 1} 级提示（{step}）' if hints < 3 else step)
            + '</p>'
        )
    return f"""<aside class="practice-plan">
      <div class="week-heading"><strong>{escape(plan.name)}</strong>
      <span>已解 {completed}/{len(plan.ids)}</span></div>
      <progress aria-label="计划完成题数" value="{completed}" max="{len(plan.ids)}"></progress>
      <div class="week-heading"><span>本周有提交</span><b>{sum(days)} / {plan.weekly} 天</b></div>
      <div class="week-marks">{marks}</div>
      <details><summary>本次训练 · {plan.minutes} 分钟</summary><ol>{stages}</ol>{focus}</details>
{list_view}</aside>"""


def coaching_view(sessions, root, plan, profiles):
    scoped = [s for s in sessions if s["problem"] in plan.ids]
    rows = encounters(scoped)
    scores, key = diagnosis(rows)
    stats = evidence(rows)
    size = len(rows)
    repeats = [p for pid, p in profiles.items() if pid in plan.ids and len(p["rounds"]) >= 2]
    metrics = [
        ("独立首稿通过", ratio(stats["independent"], size), "未用提示或参考"),
        ("同轮修正成功", ratio(stats["recovered"], stats["missed"]), "首稿未过的题"),
        ("同模块新题", ratio(stats["transfer"], stats["opportunities"]), "除首题外独立首过"),
        ("跨轮保持", ratio(sum(p["streak"] >= 2 for p in repeats), len(repeats)), "已重做中连续两轮达标"),
    ]
    cards = "".join(
        f'<div><span>{label}</span><strong>{value}</strong><small>{desc}</small></div>'
        for label, value, desc in metrics
    )
    if key:
        label, action = DIMENSIONS[key]
        low = sum(first["review"]["scores"][key] < 3 for _, first, _ in rows.values())
        headline = f'{label} · {low}/{size} 份首稿低于 3 级'
    elif size:
        headline, action = "练习迁移", "选一道未见过的同模块题，先说出旧方法在哪个条件下会失效。"
    else:
        headline, action = "建立首稿基线", "先举例并预测输出，保存自己的思路、代码与用时。第一份评审后生成训练重点。"
    bars = "".join(
        f'<div class="skill-row{" priority" if dimension == key else ""}">'
        f'<span>{DIMENSIONS[dimension][0]}</span><progress aria-label="{DIMENSIONS[dimension][0]}" '
        f'max="4" value="{value:.3f}"></progress><b>{value:.1f} / 4</b></div>'
        for dimension, value in scores.items()
    )
    samples = []
    for pid, (s, first, last) in reversed(rows.items()):
        path = quote((s["folder"] / "report.md").relative_to(root).as_posix())
        score = first["review"]["scores"][key] if key else None
        note = f' · {DIMENSIONS[key][0]} {score}/4' if key else ""
        change = f'首稿 {first["review"]["score"]}'
        if first is not last:
            change += f' → <a href="../{path}#{last["name"]}">同轮最近 {last["review"]["score"]}</a>'
        samples.append(
            f'<li><a href="../{path}#{first["name"]}">#{pid} {escape(CATALOG[pid]["title"])}</a>'
            f'{note} · {change}</li>'
        )
    details = ""
    if samples:
        details = f"""<details><summary>查看 {size} 题的评分依据</summary>
        <p class="muted">各题取第一次评审的首稿。0 表示未展示证据，3 表示基本扎实，4 表示有充分证据。
        首稿使用提示或参考 {stats["assisted"]}/{size}。同模块新题仅作迁移线索。下列分值为复习基准。</p>
        <ul>{"".join(samples)}</ul></details>"""
    return f"""<section class="panel" id="coach">
      <div class="section-heading"><h2>教练诊断</h2><span class="muted">当前计划 · {size} 道已评首稿</span></div>
      <div class="evidence-strip">{cards}</div>
      <div class="coach-grid"><div class="training-note">
      <small>下一次刻意练习</small><h3>{headline}</h3><p>{action}</p>{details}</div>
      <div class="skill-bars">{bars}</div></div>
    </section>"""


def review_view(sessions, root):
    latest = {}
    for session in sessions:
        if not session["versions"]:
            latest.pop(session["problem"], None)
        for v in session["versions"]:
            if v["review"]:
                latest[session["problem"]] = session, v
    cards = []
    for pid, (session, attempt) in sorted(
        latest.items(), key=lambda item: item[1][1]["review"]["day"], reverse=True
    ):
        review = attempt["review"]
        p = CATALOG[pid]
        path = quote((session["folder"] / "report.md").relative_to(root).as_posix())
        question, prompt = LESSONS.get(p["topic"], ("这个方法为什么正确？", "换一个条件，重新检查结论。"))
        notes = review.get("coaching", {})
        fields = {
            "strength": "关键决定", "mistake": "问题与反例", "next_change": "自己验证",
            "time_complexity": "时间", "space_complexity": "空间", "python_lesson": "Python",
            "comparison": "取舍与参考",
        }
        explanation = "".join(
            f'<dt>{label}</dt><dd>{escape(review[key])}</dd>' for key, label in fields.items()
        )
        extra = "".join(
            f'<dt>{label}</dt><dd>{escape(notes[key])}</dd>'
            for key, label in COACHING.items() if key in notes and key != "question"
        )
        cards.append(f"""<details class="recall-card">
          <summary><b>#{pid} {escape(p["title"])}</b><span>{escape(score_label(review))}</span></summary>
          <p class="muted">{review["day"]} · {session["folder"].name} / {attempt["name"]} · {escape(p["topic"])}</p>
          <h3>{escape(notes.get("question", question))}</h3>
          <p>{escape(prompt)}</p>
          <details><summary>先自己回答，再对照评审</summary>
          <dl>{extra}{explanation}</dl>
          <a href="../{path}#{attempt["name"]}">测试和扣分依据</a> · <a href="{url(p)}">原题</a></details>
        </details>""")
    empty = '<p class="empty">完成首次评审后，这里会出现可展开的追问和解析。</p>'
    return f"""<details class="panel dashboard-detail" id="recall">
      <summary><h2>复盘与迁移</h2><span>{len(cards)} 题 · 每题最近一次评审</span></summary>
      <div class="recall-grid">{"".join(cards) or empty}</div></details>"""
