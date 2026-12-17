# Coach: Round r01, Attempt a04, Version v02; Submitted 2026-12-16 21:32:25-05:00; Active 30 min; Status: successful
from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        # Implement your solution here.
        res = {}
        for i, num in enumerate(nums):
            rem = target - num
            if rem in res:
                return [res[rem], i]
            res[num] = i

        return []

if __name__ == "__main__":
    solution = Solution()
    nums = [3,0,3]
    target = 6
    print(solution.twoSum(nums, target))

