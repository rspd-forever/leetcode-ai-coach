import os
from contextlib import redirect_stdout

import pytest
from solution import Solution


@pytest.mark.parametrize(
    ("nums", "target", "expected"),
    [
        pytest.param([2, 7, 11, 15], 9, [0, 1], id="example"),
        pytest.param([1, 2], 3, [0, 1], id="minimum-length"),
        pytest.param([-3, 4, 3, 90], 0, [0, 2], id="opposite-signs"),
        pytest.param([3, 3], 6, [0, 1], id="equal-pair"),
        pytest.param(list(range(10_000)), 19_997, [9998, 9999], id="10K late match"),
        pytest.param([0, 3, 3], 6, [1, 2], id="equal last two"),
        pytest.param([0, 1, 0], 0, [0, 2], id="two zeros apart"),
        pytest.param([1, 2, *range(100, 10_098)], 3, [0, 1], id="10K early match"),
        pytest.param([0, 0], 0, [0, 1], id="two-zeros"),
        pytest.param([-4, 8, -4], -8, [0, 2], id="negative-duplicates"),
        pytest.param([3, 2, 4], 6, [1, 2], id="half-target-first"),
        pytest.param([0, -5, 5], 0, [1, 2], id="zero-before-opposites"),
        pytest.param([-8, -2, -6, -1], -9, [0, 3], id="negative-target"),
        pytest.param([8, 8, 1, 4], 5, [2, 3], id="unrelated-duplicates"),
        pytest.param([0, 8, 1, 7], 7, [0, 3], id="zero-and-last"),
        pytest.param([10**9, 1, -(10**9)], 0, [0, 2], id="value-limits"),
        pytest.param([10**9 - 1, 4, 1], 10**9, [0, 2], id="maximum-target"),
        pytest.param([-1, 3, 1 - 10**9], -(10**9), [0, 2], id="minimum-target"),
    ],
)
def test_two_sum(nums, target, expected, request):
    values = nums
    if len(nums) == 10_000:
        values = "list(range(10000))" if target == 19_997 else "[1, 2, *range(100, 10098)]"
    request.node.user_properties.extend([
        ("input", f"nums = {values}, target = {target}"),
        ("expected", f"{expected} 或 {expected[::-1]}"),
    ])
    # Keep the snapshot's debug prints from filling pytest's capture file.
    with open(os.devnull, "w") as sink, redirect_stdout(sink):
        result = Solution().twoSum(nums.copy(), target)
    request.node.user_properties.append(("actual", repr(result)))
    if result == expected or result == expected[::-1]:
        return
    if len(result) == 2 and result[0] == result[1]:
        pytest.fail(f"下标 {result[0]} 被使用了两次，题目要求两个不同的下标。", pytrace=False)
    pytest.fail("返回的下标与唯一有效配对不符。", pytrace=False)
