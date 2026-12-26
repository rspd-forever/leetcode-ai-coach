"""Evidence from distinct first encounters and subsequent edits."""

from statistics import mean

from .catalog import CATALOG
from .journal import assistance

DIMENSIONS = {
    "correctness": ("正确性", "先找一个能让当前思路失败的最小输入，手推每一步。"),
    "efficiency": ("效率", "分别数清每项数据处理了几次、哪些对象会同时占用空间。"),
    "python": ("Python", "核对一处容器操作的返回类型、复制成本和副作用。"),
    "communication": ("表达", "先说每一步必须保持的条件，再说明它如何导出答案。"),
    "testing": ("自主测试", "提交前写一个边界输入、预期输出和理由，再手推或运行核对。"),
}

# Post-submission prompts only. They invite recall without giving a reference solution.
LESSONS = {
    "数组与哈希": ("哪些输入应当共享同一个键？", "用两个容易混淆的输入，检查是否误合并或漏合并。再算构造键本身的代价。"),
    "双指针": ("移动之后，哪些候选就被永久排除了？", "给出能安全排除它们的条件，再撤掉这个条件试找反例。"),
    "滑动窗口": ("边界变化时，保留了哪些信息？", "分别手推加入和移除一个元素。若窗口长度可变，原先的判断何时失效？"),
    "二分查找": ("你查找的是值还是分界点？", "先写区间语义。分别用空区间、单元素和重复值解释终止位置。"),
    "栈与队列": ("容器里的每个元素还在等什么？", "说明出队或弹出后为何不再需要它，再统计每个元素的进出次数。"),
    "链表": ("改写一个引用后，其余节点是否仍可到达？", "画三个节点，追踪修改前后的入口、断点与尾部。"),
    "二叉树": ("每次调用向上层承诺返回什么？", "分别写出空节点和单节点的返回值，再区分局部信息与全局答案。"),
    "图": ("两个状态何时算同一个状态？", "用带环和不连通的例子，检查重复访问、漏访问及终止条件。"),
    "堆与优先队列": ("处理到一半时，堆顶代表什么？", "改变目标排名或加入并列值，说明哪些元素可以安全丢弃。"),
    "回溯": ("两个分支会不会互相污染？", "列出进入分支、离开分支时必须相同的状态，解释剪枝为什么不会漏解。"),
    "动态规划": ("能用一句话定义一个状态吗？", "说出最小状态、依赖方向与计算顺序，再判断哪些历史信息可以舍弃。"),
}


def encounters(sessions):
    """Keep one initial draft per problem, even after many submissions or redos."""
    rows = {}
    for session in sessions:
        pid = session["problem"]
        attempts = session["versions"]
        if pid in rows or not attempts or not attempts[0]["review"]:
            continue
        last = next(v for v in reversed(attempts) if v["review"])
        rows[pid] = (session, attempts[0], last)
    return rows


def diagnosis(rows):
    if not rows:
        return {}, None
    scores = {
        key: mean(first["review"]["scores"][key] for _, first, _ in rows.values())
        for key in DIMENSIONS
    }
    key = min(scores, key=scores.get)
    return scores, key if scores[key] < 3 else None


def independent_pass(attempt):
    return attempt["independent"] and attempt["review"]["solved"]


def evidence(rows):
    seen = set()
    transfer = []
    for pid, (_, first, _) in rows.items():
        topic = CATALOG[pid]["topic"]
        if topic in seen:
            transfer.append(first)
        seen.add(topic)
    return {
        "independent": sum(independent_pass(first) for _, first, _ in rows.values()),
        "assisted": sum(bool(first["hints"] or first["consulted"]) for _, first, _ in rows.values()),
        "recovered": sum(
            not first["review"]["solved"] and last["review"]["solved"]
            for _, first, last in rows.values()
        ),
        "missed": sum(not first["review"]["solved"] for _, first, _ in rows.values()),
        "transfer": sum(map(independent_pass, transfer)),
        "opportunities": len(transfer),
    }


def hint_state(session):
    events = assistance(session["folder"]) if session else []
    hints = [event["text"] for event in events if event["kind"] == "hint"]
    labels = ("用例与条件", "识别模式", "状态与分支", "三级提示已用完")
    return len(hints), labels[min(len(hints), 3)]


def brief(sessions, plan, pid, session):
    """Summarize the current round without disclosing a solution or a prior draft."""
    rows = encounters([s for s in sessions if s["problem"] in plan.ids])
    _, key = diagnosis(rows)
    attempts = session["versions"]
    count, step = hint_state(session)
    print(f'#{pid} {CATALOG[pid]["title"]} · {session["folder"].name} · {len(attempts)} 次提交')
    if key:
        label, action = DIMENSIONS[key]
        print(f"{len(rows)} 道已评首稿 · 训练 {label} · {action}")
    print(" → ".join(f"{name} {minutes} 分" for name, minutes, _ in plan.stages))
    print(f"已用提示 {count}/3 · {step}（仅在主动请求时提供）")
    if session["follow_up"]:
        print("通过后仍在优化。对照原思路验证取舍，或说「本题收尾」。")
    if pending := next((v for v in attempts if not v["review"]), None):
        print(f'先处理 {pending["name"]} · ' + (
            "待测试" if pending["status"] == "pending" else "待评审"
        ))
    elif attempts:
        print("本轮上次行动项 · " + attempts[-1]["review"]["next_change"])
