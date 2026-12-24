"""Repeat snapshot benchmarks and record local runtime and memory evidence."""

import importlib.util
import copy
import statistics
import time
import tracemalloc
from pathlib import Path


def run(version_folder: Path, repeats: int = 7, warmups: int = 2):
    if repeats < 3:
        raise ValueError("benchmark 至少重复 3 次")
    spec = importlib.util.spec_from_file_location("benchmark_cases", version_folder / "benchmark.py")
    if spec is None or spec.loader is None:
        raise ValueError(f"{version_folder} 中没有可加载的 benchmark.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = getattr(module, "CASES", None)
    if not cases:
        raise ValueError("benchmark.py 需要定义非空 CASES")

    solution_spec = importlib.util.spec_from_file_location("benchmark_solution", version_folder / "solution.py")
    if solution_spec is None or solution_spec.loader is None:
        raise ValueError(f"{version_folder} 中没有 solution.py")
    solution_module = importlib.util.module_from_spec(solution_spec)
    solution_spec.loader.exec_module(solution_module)
    function_name = getattr(module, "FUNCTION", "twoSum")
    try:
        function = getattr(solution, function_name)
    except AttributeError as exc:
        raise ValueError(f"solution.py 没有 {function_name} 方法") from exc
    results = []
    for case in cases:
        name = case["name"]
        factory = case.get("args_factory")

        def inputs():
            if factory is not None:
                value = factory()
                return value if isinstance(value, tuple) and len(value) == 2 and isinstance(value[1], dict) else (value, {})
            return copy.deepcopy(case.get("args", ())), copy.deepcopy(case.get("kwargs", {}))

        for _ in range(warmups):
            args, kwargs = inputs()
            function = getattr(solution_module.Solution(), function_name)
            function(*args, **kwargs)
        timings = []
        peaks = []
        for _ in range(repeats):
            args, kwargs = inputs()
            function = getattr(solution_module.Solution(), function_name)
            tracemalloc.start()
            started = time.perf_counter_ns()
            function(*args, **kwargs)
            elapsed = (time.perf_counter_ns() - started) / 1_000_000
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            timings.append(elapsed)
            peaks.append(peak / (1024 * 1024))
        results.append({
            "name": name,
            "size": case.get("size"),
            "repeats": repeats,
            "time_ms": {
                "mean": round(statistics.mean(timings), 6),
                "median": round(statistics.median(timings), 6),
                "stdev": round(statistics.stdev(timings), 6) if repeats > 1 else 0,
            },
            "memory_mb": {
                "mean": round(statistics.mean(peaks), 6),
                "median": round(statistics.median(peaks), 6),
                "peak": round(max(peaks), 6),
            },
        })
    return {"schema": 1, "repeats": repeats, "warmups": warmups, "cases": results}
