# Coach: Round r01, Attempt a02; Submitted 2026-12-14 23:06:05-05:00; Active 5 min; Status: failed
from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        # Implement your solution here.
        for i in range(len(nums)):
            for j in range(1, len(nums)):
                print(i, j)
                if nums[i] + nums[j] == target:
                    return [i, j]

        return []

if __name__ == "__main__":
    solution = Solution()
    nums = [3, 2, 4]
    target = 6
    print(solution.twoSum(nums, target))
    print(list(range(len(nums))))