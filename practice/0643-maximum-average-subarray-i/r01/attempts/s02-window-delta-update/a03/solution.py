class Solution:
    def findMaxAverage(self, nums: list[int], k: int) -> float:
        sum_max = None
        cum_sum = 0
        for i in range(0, len(nums)):
            if i < k:
                cum_sum += nums[i]
            else:
                cum_sum += nums[i] - nums[i-k]
                
            sum_max = cum_sum if not sum_max or cum_sum > sum_max else sum_max
        
        return sum_max / k

if __name__ == '__main__':
    print(Solution().findMaxAverage([-1], 1))
