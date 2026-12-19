# Coach: Round r01, Attempt a01, Version v01; Submitted 2026-12-18 20:31:51-05:00; Active 2 min; Status: successful
# Write your approach and Python implementation here.
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        if len(set(nums)) == len(nums):
            return False
        else:
            return True

