class Solution:
    def findMaxAverage(self, nums: list[int], k: int) -> float:
        sum_max = sum(nums[:k])
        for i in range(1, len(nums)-k+1):
            sum_temp = sum(nums[i:i+k])
            sum_max = sum_temp if sum_temp > sum_max else sum_max

        return sum_max / k

if __name__ == '__main__':
    print(Solution().findMaxAverage([1,2,3,4], 2))
