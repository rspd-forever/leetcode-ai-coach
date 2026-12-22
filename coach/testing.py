"""Run snapshot-local pytest cases and collect a concise JUnit summary."""

import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory


def run(version_folder: Path):
    version = version_folder.name
    if not re.fullmatch(r"a\d{2,}", version):
        raise ValueError(f"无效的提交快照名称：{version}")
    if not version_folder.is_dir():
        raise ValueError(f"找不到提交快照 {version}")
    test_files = sorted(version_folder.glob("test_*.py"))
    if not test_files:
        raise ValueError(f"{version} 中没有 test_*.py；请先为该快照添加测试")

    with TemporaryDirectory(dir=version_folder, prefix=".coach-test-") as temp:
        report = Path(temp) / "junit.xml"
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "--junitxml",
            str(report),
            *(path.name for path in test_files),
        ]
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            completed = subprocess.run(
                command,
                cwd=version_folder,
                env=env,
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            output = _text(exc.stdout) + _text(exc.stderr)
            return {
                "command": "python -m coach test <problem> " + version,
                "exit_code": 124,
                "passed": 0,
                "failed": 0,
                "errors": 1,
                "skipped": 0,
                "duration_seconds": 60,
                "cases": [],
                "output": output + "\n测试运行超过 60 秒，已终止。",
            }

        output = completed.stdout + completed.stderr
        if "No module named pytest" in output:
            raise ValueError("当前 Python 环境未安装 pytest；请运行 python -m pip install -e '.[dev]'")

        cases = []
        if report.exists():
            try:
                root = ET.parse(report).getroot()
            except ET.ParseError as exc:
                raise ValueError(f"pytest 生成了无法读取的 JUnit 报告：{exc}") from exc
            for case in root.iter("testcase"):
                failure = case.find("failure")
                error = case.find("error")
                skipped = case.find("skipped")
                if failure is not None:
                    outcome = "failed"
                elif error is not None:
                    outcome = "error"
                elif skipped is not None:
                    outcome = "skipped"
                else:
                    outcome = "passed"
                detail = failure if failure is not None else error if error is not None else skipped
                values = {
                    prop.get("name"): prop.get("value", "")
                    for prop in case.findall("properties/property")
                    if prop.get("name") in ("input", "expected", "actual")
                }
                cases.append(
                    {
                        **values,
                        "name": case.get("name", "unnamed"),
                        "outcome": outcome,
                        "duration_seconds": float(case.get("time", 0)),
                        "detail": (
                            detail.get("message") or (detail.text or "").strip()
                            if detail is not None
                            else ""
                        ),
                    }
                )

        passed = sum(case["outcome"] == "passed" for case in cases)
        failed = sum(case["outcome"] == "failed" for case in cases)
        errors = sum(case["outcome"] == "error" for case in cases)
        skipped = sum(case["outcome"] == "skipped" for case in cases)
        if completed.returncode and not cases:
            errors = 1
        return {
            "command": "python -m coach test <problem> " + version,
            "exit_code": completed.returncode,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "duration_seconds": sum(case["duration_seconds"] for case in cases),
            "cases": cases,
            "output": output,
        }


def _text(value):
    if value is None:
        return ""
    return value.decode(errors="replace") if isinstance(value, bytes) else value
