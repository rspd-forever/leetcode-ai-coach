# Write your approach and Python implementation here.
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        unique_nums = set()
        for x in nums:
            if x in unique_nums:
                return True
            unique_nums.add(x)
        return False

if __name__ == '__main__':
    nums = [1,2,3,1]
    print(Solution().containsDuplicate(nums))