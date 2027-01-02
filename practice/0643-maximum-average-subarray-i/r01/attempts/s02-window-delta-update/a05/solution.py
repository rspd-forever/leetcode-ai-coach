class Solution:
    def findMaxAverage(self, nums: list[int], k: int) -> float:
        sum_max = cum_sum = sum(nums[:k])
        for i in range(k, len(nums)):
            cum_sum += nums[i] - nums[i-k]
            sum_max = cum_sum if cum_sum > sum_max else sum_max
        
        return sum_max / k

if __name__ == '__main__':
    print(Solution().findMaxAverage([1, 0], 1))
