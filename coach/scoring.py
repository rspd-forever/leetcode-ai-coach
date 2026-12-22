"""Report scores for the solution and the interview, independent of scheduling."""

DRAFT_COMMENT = "# Write your approach and Python implementation here."
TEMPLATE_COMMENTS = {DRAFT_COMMENT, "# Implement your solution here."}

SOLUTION = {
    "correctness": ("正确性", 40),
    "time": ("时间效率", 25),
    "space": ("空间效率", 15),
    "clarity": ("代码质量", 10),
    "style": ("Python 风格", 10),
}
INTERVIEW = {
    "communication": ("表达", 15),
    "testing": ("自主测试", 10),
    "timing": ("时间管理", 5),
}


def report_scores(rubric, attempt, source_lines=()):
    if not isinstance(rubric, dict) or set(rubric) != {"deductions", *INTERVIEW}:
        raise ValueError("rubric 需要 deductions、communication、testing、timing")
    deductions = rubric["deductions"]
    if not isinstance(deductions, list):
        raise ValueError("deductions 应为数组")
    points = {key: limit for key, (_, limit) in SOLUTION.items()}
    applied = []
    for item in deductions:
        if not isinstance(item, dict) or set(item) - {"line"} != {"category", "points", "reason"}:
            raise ValueError("每条扣分需要 category、points、reason")
        if "line" in item and (type(item["line"]) is not int or item["line"] < 1):
            raise ValueError("代码行号应为正整数")
        key, loss = item["category"], item["points"]
        if (
            not isinstance(key, str)
            or key not in points
            or type(loss) is not int
            or not 0 < loss <= points[key]
        ):
            raise ValueError("答案扣分超出维度范围")
        if not isinstance(item["reason"], str) or not item["reason"].strip():
            raise ValueError("请写明具体扣分原因")
        line = item.get("line")
        if (
            key in {"clarity", "style"}
            and line and line <= len(source_lines)
            and source_lines[line - 1].strip() in TEMPLATE_COMMENTS
        ):
            continue
        applied.append(item)
        points[key] -= loss
    solution = sum(points.values())
    independence = 0 if attempt["consulted"] else (20, 16, 10, 5)[min(attempt["hints"], 3)]
    interview = solution / 2 + independence
    for key, (label, limit) in INTERVIEW.items():
        item = rubric[key]
        if not isinstance(item, dict) or set(item) != {"points", "reason"}:
            raise ValueError(f"{label}需要 points 和 reason")
        if type(item["points"]) is not int or not 0 <= item["points"] <= limit:
            raise ValueError(f"{label}应在 0–{limit} 分之间")
        if not isinstance(item["reason"], str) or not item["reason"].strip():
            raise ValueError(f"请写明{label}评分依据")
        interview += item["points"]
    return {
        "deductions": applied,
        "solution": solution,
        "points": points,
        "independence": independence,
        "raw": interview,
        "interview": int(interview + 0.5),
    }


def score_label(review):
    if rating := review.get("report_scores"):
        return f"答案 {rating['solution']}/100 · 面试 {rating['interview']}/100"
    return f"原评分 {review['score']}/100"
