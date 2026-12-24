"""Compare archived solutions using the complete a02 regression input set."""

import platform
import runpy
import statistics
import sys
from pathlib import Path
from time import perf_counter_ns


def main():
    folder = Path(__file__).resolve().parent
    test_folder = folder / "attempts" / "a02"
    sys.path.insert(0, str(test_folder))
    tests = runpy.run_path(str(test_folder / "test_solution.py"))
    parameters = tests["test_valid_palindrome"].pytestmark[0].args[1]
    cases = [parameter.values for parameter in parameters]
    solutions = {
        name: runpy.run_path(str(folder / "attempts" / name / "solution.py"))["Solution"]
        for name in ("a01", "a02")
    }
    timings = {name: [] for name in solutions}
    correctness = {}
    for round_number in range(12):
        order = list(solutions)
        if round_number % 2:
            order.reverse()
        for name in order:
            elapsed = 0
            passed = 0
            for text, expected in cases:
                solve = solutions[name]().isPalindrome
                start = perf_counter_ns()
                actual = solve(text)
                elapsed += perf_counter_ns() - start
                passed += actual is expected
            correctness[name] = passed
            if round_number:
                timings[name].append(elapsed / 1_000_000)
    print(f"Python {platform.python_version()} · {platform.system()} {platform.machine()}")
    print(f"{len(cases)} inputs · 1 warm-up · 11 measured rounds · milliseconds")
    for name, samples in timings.items():
        print(f"{name}: {statistics.median(samples):.2f} ms · {correctness[name]}/{len(cases)} passed")
        print("samples: " + ", ".join(f"{sample:.2f}" for sample in samples))


if __name__ == "__main__":
    main()
