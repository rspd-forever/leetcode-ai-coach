class Solution:
    def findMaxAverage(self, nums: list[int], k: int) -> float:
        sum_max = sum(nums[:k])
        for i in range(1, len(nums)-k+1):
            if nums[k+i-1] > nums[i-1]:
                sum_max += nums[k+i-1] - nums[i-1]

        return sum_max / k

if __name__ == '__main__':
    print(Solution().findMaxAverage([0,4,0,3,2], 1))
