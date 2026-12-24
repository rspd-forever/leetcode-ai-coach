# Write your approach and Python implementation here.
class Solution():
    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        seen = {}
        for i, x in enumerate(numbers):
            res = target - x
            if res in seen:
                return[seen[res], i+1]
            seen[x] = i+1


if __name__ == '__main__':
    res = Solution().twoSum([1,2,3,4],6)
    print(res)