from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        # Implement your solution here.
        for i in range(len(nums)):
            for j in range(len(nums)-1):
                if nums[i] + nums[j] == target:
                    return [i, j]

        return []

if __name__ == "__main__":
    solution = Solution()
    nums = [2, 7, 11, 15]
    target = 9
    print(solution.twoSum(nums, target))