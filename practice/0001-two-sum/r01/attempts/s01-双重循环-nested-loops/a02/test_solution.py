import pytest
from solution import Solution


@pytest.mark.parametrize(
    ("nums", "target", "expected"),
    [
        pytest.param([2, 7, 11, 15], 9, [0, 1], id="standard-example"),
        pytest.param([3, 2, 4], 6, [1, 2], id="learner-example-pair-after-first-index"),
        pytest.param([3, 3], 6, [0, 1], id="two-equal-values"),
        pytest.param([0, 3, 3], 6, [1, 2], id="equal-values-after-first-index"),
        pytest.param([-3, 4, 3, 90], 0, [0, 2], id="negative-and-positive"),
        pytest.param([0, 1, 0], 0, [0, 2], id="two-zeroes"),
        pytest.param([1, 2, *range(100, 10_098)], 3, [0, 1], id="maximum-length-early-match"),
    ],
)
def test_two_sum(nums, target, expected, request):
    values = nums if len(nums) < 20 else "[1, 2, *range(100, 10098)]"
    request.node.user_properties.extend([
        ("input", f"nums = {values}, target = {target}"),
        ("expected", f"{expected} 或 {expected[::-1]}"),
    ])
    result = Solution().twoSum(nums.copy(), target)
    request.node.user_properties.append(("actual", repr(result)))
    if result == expected or result == expected[::-1]:
        return
    if len(result) == 2 and result[0] == result[1]:
        pytest.fail(f"下标 {result[0]} 被使用了两次，题目要求两个不同的下标。", pytrace=False)
    pytest.fail("返回的下标与唯一有效配对不符。", pytrace=False)
