"""Personal goals live with practice records, independent of the shared catalog."""

from dataclasses import asdict, dataclass
from datetime import timedelta

from .catalog import CATALOG
from .journal import read, write


@dataclass(frozen=True)
class Plan:
    name: str = "首轮通关"
    weekly: int = 4
    minutes: int = 30
    problems: tuple[int, ...] = ()
    focus: int = 0

    def __post_init__(self):
        if not isinstance(self.name, str) or not 1 <= len(self.name.strip()) <= 48:
            raise ValueError("计划名需要 1–48 个字符")
        if type(self.weekly) is not int or not 1 <= self.weekly <= 7:
            raise ValueError("每周训练天数应为 1–7")
        if type(self.minutes) is not int or not 10 <= self.minutes <= 180:
            raise ValueError("每次训练应为 10–180 分钟")
        if not isinstance(self.problems, (tuple, list)) or any(
            type(pid) is not int or pid not in CATALOG for pid in self.problems
        ) or len(set(self.problems)) != len(self.problems):
            raise ValueError("题单需使用题库中不重复的题号")
        object.__setattr__(self, "problems", tuple(self.problems))
        if type(self.focus) is not int or (self.focus and self.focus not in self.ids):
            raise ValueError("指定题目需在计划内，使用 0 解除指定")

    @property
    def ids(self):
        return self.problems or tuple(CATALOG)

    @property
    def stages(self):
        clarify = max(2, round(self.minutes * .15))
        check = max(2, round(self.minutes * .2))
        explain = max(2, round(self.minutes * .15))
        return (
            ("澄清", clarify, "举一个自己的例子，先预测输出。"),
            ("独立实现", self.minutes - clarify - check - explain, "先给出可行基线，说明每一步为什么成立。"),
            ("自测", check, "写出一个最小输入和一个容易出错的边界，核对预期和实际。"),
            ("复述", explain, "合上代码，解释成立条件、时间和额外空间。"),
        )


def load_plan(root):
    path = root / "practice/plan.json"
    if not path.exists():
        return Plan()
    data = read(path)
    if not isinstance(data, dict) or data.keys() - asdict(Plan()).keys():
        raise ValueError("请核对 practice/plan.json 的字段")
    return Plan(**data)


def configure(root, args):
    settings = asdict(load_plan(root))
    for key in settings:
        value = getattr(args, key)
        if value is not None:
            settings[key] = value
    plan = Plan(**settings)
    write(root / "practice/plan.json", asdict(plan))
    return plan


def week_days(sessions, plan, day):
    monday = day - timedelta(days=day.weekday())
    dates = {
        v.get("submitted_on", s["day"])
        for s in sessions if s["problem"] in plan.ids
        for v in s["versions"]
    }
    return [(monday + timedelta(days=i)).isoformat() in dates for i in range(7)]


def plan_progress(plan, profiles):
    return sum(pid in profiles and profiles[pid]["ever_solved"] for pid in plan.ids)
