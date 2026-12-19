# Coach: Round r01, Attempt a02, Version v02; Submitted 2026-12-18 20:40:21-05:00; Active 2 min; Status: successful
# Write your approach and Python implementation here.
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        return not (len(set(nums)) == len(nums))



