from collections import defaultdict
from datetime import date, timedelta
from statistics import mean

from .catalog import CATALOG, TOPICS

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


def recommend(sessions, day):
    profiles = summarize(sessions)
    today = day.isoformat()
    latest = {s["problem"]: s for s in sessions}
    todays = [
        s for s in latest.values()
        if s["day"] == today or any(v.get("submitted_on") == today for v in s["versions"])
    ]

    def priority(session):
        versions = session["versions"]
        return bool(versions and versions[-1]["review"])

    picks = [
        (s["problem"], "今日已评审" if priority(s) else "今日进行中")
        for s in sorted(todays, key=priority)[:2]
    ]

    def in_display_order():
        return sorted(picks, key=lambda pick: pick[1] == "今日已评审")[:2]

    used = {s["problem"] for s in todays}
    for pid, s in latest.items():
        if len(picks) >= 2:
            return in_display_order()
        if pid not in used and (not s["versions"] or not s["versions"][-1]["review"]):
            picks.append((pid, "继续上次练习"))
            used.add(pid)
    first_round_solved = {
        session["problem"]
        for session in sessions
        if session["folder"].name == "r01"
        and any(v["review"] and v["review"]["solved"] for v in session["versions"])
    }
    first_round_complete = len(first_round_solved) >= len(CATALOG)
    due = [pid for pid in due_ids(profiles, day) if pid not in used] if first_round_complete else []
    if due and len(picks) < 2:
        picks.append((due[0], "到期复习 · 从空白重做"))
        used.add(due[0])

    stats = topic_stats(profiles)
    unseen = [p for i, p in CATALOG.items() if i not in latest and i not in used]
    weak = [t for t in TOPICS if stats[t]["count"] and stats[t]["score"] < 70]
    # Visit foundations in order, then revisit each topic for deeper coverage.
    for threshold in (2, 4, 99):
        if len(picks) >= 2:
            break
        # After the foundation pass, emphasize streaming, selection and search for quant dev.
        target_topics = ["滑动窗口", "二分查找", "堆与优先队列"] if threshold > 2 else []
        for topic in dict.fromkeys(weak + target_topics + list(TOPICS)):
            st = stats[topic]
            if st["count"] >= threshold:
                continue
            options = [p for p in unseen if p["topic"] == topic]
            if not options:
                continue
            level = "Easy" if st["score"] is None or st["score"] < 70 else "Medium"
            if st["count"] >= 3 and st["score"] is not None and st["score"] >= 85:
                level = "Hard"
            options.sort(key=lambda p: (p["difficulty"] != level, p["difficulty"] == "Hard"))
            picks.append((options[0]["id"], "薄弱方向专项" if topic in weak else "按学习路线探索"))
            return in_display_order()
    if due[1:] and len(picks) < 2:
        picks.append((due[1], "到期复习 · 从空白重做"))
    return in_display_order()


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
