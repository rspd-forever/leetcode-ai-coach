# Write your approach and Python implementation here.
class Solution():
    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        left, right = 0, len(numbers) - 1
        while left < right:
            total = numbers[left] + numbers[right]
            if total == target:
                return [left + 1, right + 1]
            if total < target:
                left += 1
            else:
                right -= 1


if __name__ == '__main__':
    res = Solution().twoSum([1,2,3,4],6)
    print(res)
