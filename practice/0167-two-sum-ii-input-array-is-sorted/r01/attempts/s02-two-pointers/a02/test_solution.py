import pytest
from solution import Solution


@pytest.mark.parametrize(
    ("numbers", "target", "expected", "display"),
    [
        pytest.param([2, 7, 11, 15], 9, [1, 2], "[2, 7, 11, 15]", id="example"),
        pytest.param([2, 7], 9, [1, 2], "[2, 7]", id="minimum-length"),
        pytest.param([1, 5, 9], 10, [1, 3], "[1, 5, 9]", id="first-and-last"),
        pytest.param([3, 3], 6, [1, 2], "[3, 3]", id="equal-values"),
        pytest.param([1, 1, 2, 4, 5], 7, [3, 5], "[1, 1, 2, 4, 5]", id="unrelated-duplicates"),
        pytest.param([-5, -2, 1, 3, 8], 6, [2, 5], "[-5, -2, 1, 3, 8]", id="negative-values"),
        pytest.param(
            [1] * 29_998 + [1000, 1000],
            2000,
            [29_999, 30_000],
            "[1] * 29,998 + [1000, 1000]",
            id="maximum-length",
        ),
    ],
)
def test_two_sum(numbers, target, expected, display, request):
    actual = Solution().twoSum(numbers, target)
    request.node.user_properties.extend(
        [
            ("input", f"numbers = {display}, target = {target}"),
            ("expected", repr(expected)),
            ("actual", repr(actual)),
        ]
    )
    assert actual == expected
