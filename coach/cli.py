import argparse
import sys
from datetime import date
from pathlib import Path

from . import journal
from .catalog import CATALOG, url
from .reports import render
from .scheduler import recommend
from .testing import run as run_tests


def parser():
    p = argparse.ArgumentParser(description="练习手记 · Python 面试训练")
    p.add_argument("--root", type=Path, default=Path.cwd(), help="学习仓库目录")
    p.add_argument(
        "--date", type=date.fromisoformat, default=date.today(), help="记录日期 YYYY-MM-DD"
    )
    actions = p.add_subparsers(dest="action", required=True)
    for name in ("init", "today", "report"):
        actions.add_parser(name)
    for name in ("start", "hint", "consult", "submit", "test", "refs", "review"):
        cmd = actions.add_parser(name)
        cmd.add_argument("problem", type=int)
        if name == "start":
            cmd.add_argument("--mock", action="store_true", help="标记为模拟面试")
        else:
            cmd.add_argument("--session", type=date.fromisoformat, help="指定一轮练习的开始日期")
        if name in ("hint", "consult"):
            cmd.add_argument("message", help="记录提示或查阅的资料")
        if name == "submit":
            cmd.add_argument("--minutes", required=True, type=int, help="本轮累计用时")
        if name == "test":
            cmd.add_argument("version", help="要测试的提交快照，如 v01")
        if name == "review":
            cmd.add_argument("version")
            cmd.add_argument("feedback", type=Path)
    return p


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
        sessions = journal.history(root, day)
        if a.action == "today":
            for pid, reason in recommend(sessions, day):
                p = CATALOG[pid]
                print(
                    f"#{pid} {p['title']} · {p['difficulty']} · {reason}\n{p['constraints']}\n{url(p)}"
                )
        elif a.action not in ("init", "report"):
            pid = a.problem
            if pid not in CATALOG:
                raise ValueError("此题尚未加入题库，请先登记题号和来源")
            if a.action == "start":
                matches = [s for s in sessions if s["problem"] == pid]
                pending = matches and (
                    not matches[-1]["versions"] or not matches[-1]["versions"][-1]["review"]
                )
                start_day = date.fromisoformat(matches[-1]["day"]) if pending else day
                folder = journal.directory(root, pid, start_day)
                if (
                    a.mock
                    and (folder / "start.json").exists()
                    and journal.read(folder / "start.json")["mode"] != "mock"
                ):
                    raise ValueError("该题已有普通练习，请另选一题进行模拟")
                print(journal.begin(folder, pid, start_day, "mock" if a.mock else "practice"))
                print(CATALOG[pid]["constraints"], url(CATALOG[pid]), sep="\n")
            else:
                folder = journal.current_session(root, pid, day, a.session)
                if a.action in ("hint", "consult"):
                    journal.assist(folder, a.message, reveal=a.action == "consult")
                if a.action == "submit":
                    print(journal.submit(folder, a.minutes))
                if a.action == "test":
                    result = run_tests(folder, a.version)
                    journal.record_test_run(folder, a.version, result, day)
                    print(
                        f"{a.version} · {result['passed']} 通过 · {result['failed']} 失败 · "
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
                    exit_code = int(result["exit_code"] != 0)
                if a.action == "refs":
                    if not journal.load_session(folder)["versions"]:
                        raise ValueError("先保存自己的尝试，再打开复盘资料")
                    p = CATALOG[pid]
                    print(p["doocs"], p["endless"] or "灵茶精选索引未收录此题", sep="\n")
                if a.action == "review":
                    review = journal.assess(folder, a.version, journal.read(a.feedback), day)
                    print(f"{a.version} · {review['score']}/100")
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
