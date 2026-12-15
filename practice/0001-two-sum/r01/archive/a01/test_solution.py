import pytest

from solution import Solution


@pytest.mark.parametrize(
    ("nums", "target"),
    [
        ([2, 7, 11, 15], 9),
        ([1, 2], 3),
        ([-3, 4, 3, 90], 0),
        ([3, 3], 6),
        (list(range(10_000)), 19_997),
    ],
)
def test_two_sum_returns_two_distinct_valid_indices(nums, target):
    result = Solution().twoSum(nums, target)

    assert len(result) == 2
    i, j = result
    assert 0 <= i < len(nums)
    assert 0 <= j < len(nums)
    assert i != j
    assert nums[i] + nums[j] == target
