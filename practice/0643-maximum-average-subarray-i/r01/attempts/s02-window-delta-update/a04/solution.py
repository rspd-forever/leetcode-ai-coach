class Solution:
    def findMaxAverage(self, nums: list[int], k: int) -> float:
        sum_max = 0
        cum_sum = 0
        for i in range(0, len(nums)):
            if i < k:
                cum_sum += nums[i]
                sum_max = cum_sum
            else:
                cum_sum += nums[i] - nums[i-k]
                sum_max = cum_sum if cum_sum > sum_max else sum_max
        
        return sum_max / k

if __name__ == '__main__':
    print(Solution().findMaxAverage([1, -1], 2))
