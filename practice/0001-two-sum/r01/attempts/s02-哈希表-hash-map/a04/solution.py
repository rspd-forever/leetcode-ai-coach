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

