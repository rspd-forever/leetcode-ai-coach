from collections import defaultdict
from datetime import date, timedelta
from statistics import mean

from .catalog import CATALOG, TOPICS
from .plan import Plan, plan_progress

INTERVALS = (14, 30, 60, 120, 240, 365)


def reviewed(session):
    return [v for v in session["versions"] if v["review"]]


def qualified(v):
    return v["independent"] and v["review"]["solved"] and v["review"]["score"] >= 75


def summarize(sessions):
    profiles = defaultdict(lambda: {"rounds": [], "streak": 0, "ever_solved": False})
    for s in sessions:
        versions = reviewed(s)
        if not versions:
            continue
        pid, first, last = s["problem"], versions[0], versions[-1]
        profile = profiles[pid]
        # Only a new blank-page sitting can advance the interval.
        profile["streak"] = (
            profile["streak"] + 1 if qualified(first) and last["review"]["solved"] else 0
        )
        profile["rounds"].append(s)
        profile["ever_solved"] |= any(v["review"]["solved"] for v in versions)
        profile["first"] = first
        profile["last"] = last
        interval = INTERVALS[min(profile["streak"], len(INTERVALS) - 1)]
        profile["due"] = date.fromisoformat(last["review"]["day"]) + timedelta(days=interval)
    return dict(profiles)


def topic_stats(profiles):
    stats = {}
    for topic in TOPICS:
        items = [p for pid, p in profiles.items() if CATALOG[pid]["topic"] == topic]
        scores = [p["first"]["review"]["score"] for p in items]
        stats[topic] = {
            "count": len(items),
            "total": sum(p["topic"] == topic for p in CATALOG.values()),
            "mastered": sum(p["streak"] >= 2 for p in items),
            "score": round(mean(scores)) if scores else None,
        }
    return stats


def due_ids(profiles, day):
    return sorted(
        (i for i, p in profiles.items() if p["due"] <= day),
        key=lambda i: (profiles[i]["due"], profiles[i]["first"]["review"]["score"], i),
    )


def recommend(sessions, day, plan=None):
    """Rank actual pending work before new problems. A custom list sets its own order."""
    plan = plan or Plan()
    sessions = [s for s in sessions if s["problem"] in plan.ids]
    profiles = summarize(sessions)
    latest = {s["problem"]: s for s in sessions}
    picks = []

    def add(pid, reason):
        if pid and pid not in {p for p, _ in picks} and len(picks) < 2:
            picks.append((pid, reason))

    add(plan.focus, "指定主练")
    for pid, session in latest.items():
        pending = next((v for v in session["versions"] if not v["review"]), None)
        if pending:
            add(pid, f'继续 {pending["name"]} · ' + {
                "successful": "待评审", "failed": "待修正与评审", "pending": "待测试",
            }[pending["status"]])
    for pid, session in reversed(latest.items()):
        if session.get("follow_up"):
            add(pid, "提示后继续优化")
        elif reviewed(session) and not reviewed(session)[-1]["review"]["solved"]:
            add(pid, "按评审修正")
    for pid, session in reversed(latest.items()):
        if not session["versions"]:
            add(pid, "今日进行中" if session["day"] == day.isoformat() else "继续上次练习")
    if plan_progress(plan, profiles) == len(plan.ids):
        for pid in due_ids(profiles, day):
            add(pid, "到期复习 · 从空白重做")
        return picks
    if plan.problems:
        for pid in plan.ids:
            if pid not in latest:
                add(pid, "按自选题单顺序")
        return picks

    stats = topic_stats(profiles)
    weak = [t for t in TOPICS if stats[t]["count"] >= 2 and stats[t]["score"] < 70]
    for threshold in (2, 4, len(CATALOG)):
        targets = ["滑动窗口", "二分查找", "堆与优先队列"] if threshold > 2 else []
        for topic in dict.fromkeys(weak + targets + list(TOPICS)):
            if len(picks) >= 2:
                return picks
            st = stats[topic]
            if st["count"] >= threshold:
                continue
            options = [p for i, p in CATALOG.items() if i not in latest and p["topic"] == topic]
            level = "Easy" if st["score"] is None or st["score"] < 70 else "Medium"
            if st["count"] >= 3 and st["score"] >= 85:
                level = "Hard"
            options.sort(key=lambda p: (p["difficulty"] != level, p["difficulty"] == "Hard"))
            for problem in options:
                if problem["id"] not in {pid for pid, _ in picks}:
                    add(problem["id"], "薄弱方向专项" if topic in weak else "按学习路线探索")
                    break
    return picks


def readiness(profiles):
    if not profiles:
        return None
    stats = topic_stats(profiles)
    explored = [s for s in stats.values() if s["count"]]
    quality = mean(s["score"] for s in explored)
    coverage = 100 * len(explored) / len(stats)
    retention = 100 * sum(p["streak"] >= 2 for p in profiles.values()) / len(profiles)
    # Count distinct timed Medium/Hard mock problems to avoid rewarding rehearsed revisions.
    timed = sum(
        CATALOG[pid]["difficulty"] != "Easy"
        and any(
            s["mode"] == "mock" and qualified(reviewed(s)[0]) and reviewed(s)[0]["minutes"] <= 45
            for s in p["rounds"]
        )
        for pid, p in profiles.items()
    )
    mock_score = 100 * min(timed, 3) / 3
    return round(quality * 0.45 + coverage * 0.20 + retention * 0.20 + mock_score * 0.15)
