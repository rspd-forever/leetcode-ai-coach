from itertools import product

import pytest
from solution import Solution


def check(request, nums, expected, description=None):
    actual = Solution().containsDuplicate(nums)
    request.node.user_properties.extend([
        ("input", description or repr(nums)),
        ("expected", str(expected)),
        ("actual", repr(actual)),
    ])
    assert actual is expected


@pytest.mark.parametrize(
    "nums,expected",
    [
        pytest.param([1, 2, 3, 1], True, id="equal ends"),
        pytest.param([1, 2, 3, 4], False, id="all distinct"),
        pytest.param([1, 1, 1, 3, 3, 4, 3, 2, 4, 2], True, id="many repeats"),
        pytest.param([0], False, id="singleton"),
        pytest.param([0, 0], True, id="two zeros"),
        pytest.param([-1, 1], False, id="opposite signs"),
        pytest.param([-1, -2], False, id="hash collision"),
        pytest.param([-5, 0, -5], True, id="negative repeat"),
        pytest.param([5, 4, 4, 1], True, id="middle pair"),
        pytest.param([2, 0, -1, 3], False, id="mixed unique"),
        pytest.param([-10**9, 0, 10**9], False, id="limits distinct"),
        pytest.param([10**9, -10**9, 10**9], True, id="limit repeat"),
    ],
)
def test_examples(request, nums, expected):
    check(request, nums, expected)


@pytest.mark.parametrize(
    "nums,expected,description",
    [
        pytest.param(list(range(100_000)), False, "0..99999", id="100k distinct"),
        pytest.param([7] * 100_000, True, "[7] × 100000", id="100k identical"),
        pytest.param([*range(99_999), 0], True, "0..99998, 0", id="100k late repeat"),
        pytest.param([0, *range(99_999)], True, "0, 0..99998", id="100k early repeat"),
    ],
)
def test_limit(request, nums, expected, description):
    check(request, nums, expected, description)


def test_small_cross_check(request):
    count = 0
    for size in range(1, 8):
        for nums in product((-1, 0, 1), repeat=size):
            expected = any(nums[i] == nums[j] for i in range(size) for j in range(i))
            actual = Solution().containsDuplicate(list(nums))
            if actual is not expected:
                request.node.user_properties.extend([
                    ("input", repr(list(nums))), ("expected", str(expected)), ("actual", repr(actual)),
                ])
                pytest.fail(f"{nums}: expected {expected}, got {actual!r}")
            count += 1
    request.node.user_properties.extend([
        ("input", "[-1, 0, 1], lengths 1–7"),
        ("expected", "3279 matches"),
        ("actual", f"{count} matches"),
    ])
    assert count == 3279
