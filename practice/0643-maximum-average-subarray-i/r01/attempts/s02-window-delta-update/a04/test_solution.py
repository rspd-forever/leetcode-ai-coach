from itertools import product

import pytest
from solution import Solution


@pytest.mark.parametrize("nums,k,expected", [
    pytest.param([9, -10, -2], 2, -0.5, id="partial-prefix-larger-than-all-windows"),
    pytest.param([3, -3, -1, -2], 2, 0, id="zero-best-followed-by-negatives"),
    pytest.param([-10000, -10000, -10000], 3, -10000, id="full-negative-window"),
    pytest.param([-1], 1, -1, id="learner-single-negative"),
    pytest.param([0, -1], 1, 0, id="zero-best"),
    pytest.param([1, -1], 2, 0, id="partial-window"),
    pytest.param([-1, -1], 2, -1, id="negative-pair"),
    pytest.param([1, 0, 1], 1, 1, id="minimal-rebound"),
    pytest.param([0, 4, 0, 3, 2], 1, 4, id="learner-example"),
    pytest.param([2, 1, 0, 2], 2, 1.5, id="overlap-rebound"),
    pytest.param([1, 12, -5, -6, 50, 3], 4, 12.75, id="example"),
    pytest.param([1, 2, 3, 4], 2, 3.5, id="last-window"),
    pytest.param([9, 8, -9], 2, 8.5, id="first-window"),
    pytest.param([-10000], 1, -10000, id="singleton"),
    pytest.param([-8, -2, -3, -7], 2, -2.5, id="negative"),
    pytest.param([-10000, 10000, 1], 1, 10000, id="unit"),
    pytest.param([1, 1, -3], 3, -1 / 3, id="fraction"),
    pytest.param([4] * 8, 5, 4, id="ties"),
    pytest.param([10000] * 100000, 100000, 10000, id="max-size"),
    pytest.param([-1] * 50000 + [1] * 50000, 50000, 1, id="many-wide-windows"),
])
def test_average(nums, k, expected, request):
    actual = Solution().findMaxAverage(nums, k)
    data = repr(nums) if len(nums) < 100 else (
        "[10000] * 100000" if k == 100000 else "[-1] * 50000 + [1] * 50000"
    )
    request.node.user_properties.extend([
        ("input", f"nums={data}, k={k}"),
        ("expected", str(expected)), ("actual", str(actual)),
    ])
    assert actual == pytest.approx(expected, abs=1e-5)


def test_small_arrays(request):
    failures = []
    for n in range(1, 7):
        for nums in product((-2, 0, 3), repeat=n):
            prefix = [0]
            for x in nums:
                prefix.append(prefix[-1] + x)
            for k in range(1, n + 1):
                expected = max(prefix[i] - prefix[i-k] for i in range(k, n+1)) / k
                actual = Solution().findMaxAverage(list(nums), k)
                if abs(actual - expected) >= 1e-5:
                    failures.append((nums, k, expected, actual))
    request.node.user_properties.extend([
        ("input", "n=1..6, values in {-2,0,3}, all valid k"),
        ("expected", "0 mismatches"), ("actual", f"{len(failures)} mismatches"),
    ])
    assert not failures
