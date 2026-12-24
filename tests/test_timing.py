import pytest

from coach.timing import timer


def test_timer_prints_runtime_and_returns_result(monkeypatch, capsys):
    ticks = iter((1_000_000, 2_234_567))
    monkeypatch.setattr("coach.timing.perf_counter_ns", lambda: next(ticks))

    def add(left: int, *, right: int) -> int:
        return left + right

    assert timer(add, 2, right=3) == 5
    assert capsys.readouterr().out == "Runtime: 1.235 ms\n"


def test_timer_prints_runtime_and_propagates_exceptions(monkeypatch, capsys):
    ticks = iter((0, 500_000))
    monkeypatch.setattr("coach.timing.perf_counter_ns", lambda: next(ticks))

    def fail() -> None:
        raise RuntimeError("expected failure")

    with pytest.raises(RuntimeError, match="expected failure"):
        timer(fail)

    assert capsys.readouterr().out == "Runtime: 0.500 ms\n"
