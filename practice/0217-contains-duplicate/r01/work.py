# Coach: Round r01, Attempt a03, Version v03; Submitted 2026-12-18 22:14:06-05:00; Active 3 min; Status: successful
# Write your approach and Python implementation here.
class Solution:
    def containsDuplicate(self, nums: list[int]) -> bool:
        unique_nums = set()
        for x in nums:
            if x in unique_nums:
                return True
            unique_nums.add(x)
        return False

    def hash_resize(self):
        import sys
        d = {}
        prev_size = sys.getsizeof(d)
        print(f"len=0: {prev_size} bytes")

        for i in range(1, 40):
            d[f"k{i}"] = i
            cur_size = sys.getsizeof(d)
            if cur_size != prev_size:
                print(f"len={i}: {prev_size} -> {cur_size} bytes  (触发了扩容/重排)")
                prev_size = cur_size


if __name__ == '__main__':
    nums = [1,2,3,1]
    # print(Solution().containsDuplicate(nums))
    Solution().hash_resize()