import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from tempfile import mkdtemp

from . import journal
from .benchmark import run as run_benchmark
from .catalog import CATALOG, url
from .insights import brief
from .plan import configure, load_plan, plan_progress, week_days
from .reports import render
from .scheduler import recommend, summarize
from .scoring import score_label
from .testing import run as run_tests


def parser():
    p = argparse.ArgumentParser(description="练习手记 · Python 面试训练")
    p.add_argument("--root", type=Path, default=Path.cwd(), help="学习仓库目录")
    p.add_argument(
        "--date", type=date.fromisoformat, default=date.today(), help="记录日期 YYYY-MM-DD"
    )
    actions = p.add_subparsers(dest="action", required=True)
    for name in ("init", "today", "report", "migrate"):
        cmd = actions.add_parser(name)
        if name in ("today", "report"):
            cmd.add_argument("--all-branches", action="store_true", help="汇总本地做题分支")
    plan = actions.add_parser("plan", help="配置训练目标，默认覆盖全题库")
    plan.add_argument("--name", help="计划名")
    plan.add_argument("--weekly", type=int, help="每周提交天数 1–7")
    plan.add_argument("--minutes", type=int, help="建议每次练习分钟数")
    plan.add_argument("--problems", type=int, nargs="*", help="按顺序指定题号，留空恢复全库")
    plan.add_argument("--focus", type=int, help="固定主练题号，0 解除")
    for name in ("start", "brief", "finish", "hint", "consult", "submit", "test", "benchmark", "refs", "review", "series"):
        cmd = actions.add_parser(name)
        cmd.add_argument("problem", type=int)
        if name == "start":
            cmd.add_argument("--scaffold", action="store_true", help="为空白草稿生成 Python 接口")
            cmd.add_argument("--mock", action="store_true", help="标记为模拟面试")
            cmd.add_argument("--redo", action="store_true", help="从空白开始下一轮独立重做")
        else:
            cmd.add_argument("--session", help="指定轮次编号，如 r01；也兼容唯一的旧开始日期")
        if name in ("hint", "consult"):
            cmd.add_argument("message", help="记录提示或查阅的资料")
        if name == "series":
            cmd.add_argument("name", help="新解题思路的简短名称")
            cmd.add_argument("--from", dest="start_at", help="从已有尝试开始分组，如 a03")
        if name == "submit":
            duration = cmd.add_mutually_exclusive_group(required=True)
            duration.add_argument("--spent", type=int, help="本次新增用时（分钟）")
            duration.add_argument("--minutes", type=int, help="本轮累计用时（兼容旧记录）")
        if name == "test":
            cmd.add_argument("version", help="尝试编号（如 a01）或已通过的版本编号（如 v01）")
        if name == "benchmark":
            cmd.add_argument("version", help="尝试编号（如 a01）")
            cmd.add_argument("--repeats", type=int, default=7)
        if name == "review":
            cmd.add_argument("version")
            cmd.add_argument("feedback", type=Path)
    return p


def show_today(sessions, day, root):
    plan = load_plan(root)
    solved = plan_progress(plan, summarize(sessions))
    print(f"{plan.name} · {solved}/{len(plan.ids)} 题 · 本周提交 "
          f"{sum(week_days(sessions, plan, day))}/{plan.weekly} 天 · 每次 {plan.minutes} 分钟")
    picks = recommend(sessions, day, plan)
    if not picks:
        print("本计划已完成，暂无到期复习。")
    for pid, reason in picks:
        p = CATALOG[pid]
        print(f"#{pid} {p['title']} · {p['difficulty']} · {reason}\n{p['constraints']}\n{url(p)}")


def all_branches(root, day, action):
    from .branch_history import collect

    destination = Path(mkdtemp(prefix="leetcode-coach-local-"))
    try:
        collect(root, destination)
        if action == "today":
            show_today(journal.history(destination, day), day, destination)
        else:
            for session in journal.history(destination, day):
                folder = session["folder"]
                journal.update_card(folder)
            render(destination, day)
            print(destination / "progress" / "index.html")
    finally:
        if action == "today":
            from shutil import rmtree

            rmtree(destination)


def execute(a):
    root, day = a.root.resolve(), a.date
    exit_code = 0
    if a.action == "init":
        root.mkdir(exist_ok=True, parents=True)
    marker = root / "progress" / "journal.json"
    with journal.locked(root):
        if a.action == "init" and not marker.exists():
            journal.write(marker, {"schema": 1})
        if not marker.exists() or journal.read(marker) != {"schema": 1}:
            raise ValueError("请在仓库根目录运行命令，或用 --root 指向已 init 的目录")
        if getattr(a, "all_branches", False):
            all_branches(root, day, a.action)
            return 0
        plan = load_plan(root)
        sessions = journal.history(root, day)
        if a.action == "today":
            show_today(sessions, day, root)
        elif a.action == "plan":
            configure(root, a)
            show_today(sessions, day, root)
        elif a.action == "migrate":
            for old, new in journal.migrate(root):
                print(f"{old.relative_to(root)} → {new.relative_to(root)}")
        elif a.action == "report":
            for session in sessions:
                journal.update_card(session["folder"])
        elif a.action != "init":
            pid = a.problem
            if pid not in CATALOG:
                raise ValueError("此题尚未加入题库，请先登记题号和来源")
            if a.action == "start":
                matches = [s for s in sessions if s["problem"] == pid]
                previous = matches[-1] if matches else None
                if a.redo:
                    if not previous or not previous["versions"] or not previous["versions"][-1]["review"]:
                        raise ValueError("请先完成当前轮的提交和评审，再开启独立重做")
                    last = previous["versions"][-1]
                    if day.isoformat() <= last.get("submitted_on", previous["day"]):
                        raise ValueError("独立重做请在另一天开始；同日可继续提交修改版")
                folder = (
                    previous["folder"] if previous and not a.redo
                    else journal.next_round(journal.problem_directory(root, pid))
                )
                if (
                    a.mock
                    and (folder / "start.json").exists()
                    and journal.read(folder / "start.json")["mode"] != "mock"
                ):
                    raise ValueError("该题已有普通练习，请另选一题进行模拟")
                print(journal.begin(
                    folder, pid, day, "mock" if a.mock else "practice", scaffolded=a.scaffold,
                ))
                print(CATALOG[pid]["constraints"], url(CATALOG[pid]), sep="\n")
            else:
                folder = journal.current_session(sessions, pid, a.session)
                if a.action == "brief":
                    brief(sessions, plan, pid, journal.load_session(folder, day.isoformat()))
                    return 0
                if a.action == "finish":
                    session = journal.load_session(folder)
                    if not session["follow_up"]:
                        raise ValueError("当前轮没有待收尾的提示后优化")
                    hints = sum(e["kind"] == "hint" for e in journal.assistance(folder))
                    journal.write(folder / "follow-up.json", {
                        "attempt": session["versions"][-1]["name"], "hints": hints,
                    })
                    print(f"#{pid} 本次优化已收尾，保留提交与提示记录")
                if a.action in ("hint", "consult"):
                    journal.assist(folder, a.message, reveal=a.action == "consult")
                if a.action == "series":
                    item = journal.start_series(folder, a.name, a.start_at)
                    print(f'{item["id"]} · {item["title"]} · 从 {item["starts_at"]} 开始')
                if a.action == "submit":
                    submitted_at = datetime.now().astimezone()
                    minutes = a.minutes
                    if a.spent is not None:
                        if a.spent <= 0:
                            raise ValueError("本次用时应为正整数分钟")
                        previous = journal.load_session(folder)["versions"]
                        minutes = (previous[-1]["minutes"] if previous else 0) + a.spent
                    print(journal.submit(folder, minutes, day, submitted_at=submitted_at))
                if a.action == "test":
                    journal.migrate_attempts(folder)
                    visible_versions = journal.load_session(folder, day.isoformat())["versions"]
                    attempt = journal.find_attempt(visible_versions, a.version)
                    result = run_tests(folder / attempt["directory"])
                    run = journal.record_test_run(folder, attempt["name"], result, day)
                    label = journal.attempt_label(dict(attempt, version=run.get("version", attempt["version"])))
                    print(
                        f"{label} · {journal.SUBMISSION_LABELS[run['status']]} · "
                        f"{result['passed']} 通过 · {result['failed']} 失败 · "
                        f"{result['errors']} 错误 · {result['skipped']} 跳过"
                    )
                    outcome_labels = {"failed": "失败", "error": "错误"}
                    for case in result["cases"]:
                        if case["outcome"] in ("failed", "error"):
                            print(f"{outcome_labels[case['outcome']]}：{case['name']}")
                            if case["detail"]:
                                print(case["detail"])
                    if result["exit_code"] and not result["cases"]:
                        print(result["output"])
                    exit_code = int(run["status"] != "successful")
                if a.action == "benchmark":
                    journal.migrate_attempts(folder)
                    visible_versions = journal.load_session(folder, day.isoformat())["versions"]
                    attempt = journal.find_attempt(visible_versions, a.version)
                    attempt_folder = folder / attempt["directory"]
                    result = run_benchmark(attempt_folder, repeats=a.repeats)
                    journal.write(attempt_folder / "benchmark.json", result)
                    journal.update_card(folder)
                    print(
                        f'{a.version} benchmark · {len(result["cases"])} 个规模 · '
                        f'{result["repeats"]} 次重复'
                    )
                if a.action == "refs":
                    if not journal.load_session(folder, day.isoformat())["versions"]:
                        raise ValueError("先保存自己的尝试，再打开复盘资料")
                    p = CATALOG[pid]
                    print(p["doocs"], p["endless"] or "灵茶精选索引未收录此题", sep="\n")
                if a.action == "review":
                    journal.migrate_attempts(folder)
                    review = journal.assess(folder, a.version, journal.read(a.feedback), day)
                    print(f"{a.version} · {score_label(review)}")
        render(root, day)
        if a.action in ("init", "report"):
            print(root / "progress" / "index.html")
    return exit_code


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        return execute(a)
    except (OSError, ValueError, KeyError) as exc:
        print(f"coach: {exc}", file=sys.stderr)
        return 1
