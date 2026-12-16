import pytest

from solution import Solution


@pytest.mark.parametrize(
    ("nums", "target"),
    [
        pytest.param([2, 7, 11, 15], 9, id="standard-example"),
        pytest.param([3, 2, 4], 6, id="learner-example-pair-after-first-index"),
        pytest.param([3, 3], 6, id="two-equal-values"),
        pytest.param([0, 3, 3], 6, id="equal-values-after-first-index"),
        pytest.param([-3, 4, 3, 90], 0, id="negative-and-positive"),
        pytest.param([0, 1, 0], 0, id="two-zeroes"),
        pytest.param([1, 2, *range(100, 10_098)], 3, id="maximum-length-early-match"),
    ],
)
def test_two_sum_returns_distinct_indices_with_target_sum(nums, target):
    result = Solution().twoSum(nums, target)
    assert len(result) == 2
    i, j = result
    assert 0 <= i < len(nums) and 0 <= j < len(nums)
    assert i != j
    assert nums[i] + nums[j] == target
