"""Timing helpers for local practice calls."""

from collections.abc import Callable
from time import perf_counter_ns
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def timer(
    function: Callable[P, R],
    /,
    *args: P.args,
    **kwargs: P.kwargs,
) -> R:
    """Run one function call, print its runtime, and return its result."""
    started = perf_counter_ns()
    try:
        return function(*args, **kwargs)
    finally:
        elapsed_ms = (perf_counter_ns() - started) / 1_000_000
        print(f"Runtime: {elapsed_ms:.3f} ms")
