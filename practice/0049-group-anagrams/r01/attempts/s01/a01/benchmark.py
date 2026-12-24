"""Measure the full Group Anagrams regression input set."""

import importlib.util
import platform
import statistics
from pathlib import Path
from time import perf_counter_ns


def normalize(groups):
    return sorted(tuple(sorted(group)) for group in groups)


def main():
    attempt = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("group_anagrams_solution", attempt / "solution.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    solution_type = module.Solution
    cases = [
        (["eat", "tea", "tan", "ate", "nat", "bat"], [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]),
        ([""], [[""]]),
        (["a"], [["a"]]),
        (["ab", "ba", "ab", "b", ""], [["ab", "ba", "ab"], ["b"], [""]]),
        (["a" * 100, "a" * 100, "b" * 100], [["a" * 100, "a" * 100], ["b" * 100]]),
        (["ab" if i % 2 == 0 else "ba" for i in range(10_000)], None),
    ]

    def run_all():
        elapsed = 0
        for words, expected in cases:
            solver = solution_type()
            started = perf_counter_ns()
            actual = solver.groupAnagrams(words)
            elapsed += perf_counter_ns() - started
            if expected is not None and normalize(actual) != normalize(expected):
                raise AssertionError((words, expected, actual))
            if expected is None and (len(actual) != 1 or len(actual[0]) != 10_000):
                raise AssertionError("10,000-word case did not produce one complete group")
        return elapsed / 1_000_000

    run_all()
    samples = [run_all() for _ in range(11)]
    print(f"Python {platform.python_version()} · {platform.system()} {platform.machine()}")
    print("6 regression inputs · 1 warm-up · 11 measured rounds · sum of function-call times (ms)")
    print(f"median {statistics.median(samples):.4f} ms")
    print("samples " + ", ".join(f"{sample:.4f}" for sample in samples))


if __name__ == "__main__":
    main()
