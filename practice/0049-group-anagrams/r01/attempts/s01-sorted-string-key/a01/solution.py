from collections import defaultdict 

class Solution:
    def groupAnagrams(self, strs: list[str]) -> list[list[str]]:
        grouped = defaultdict(list)
        for s in strs:
            ss = ''.join(sorted(s))
            grouped[ss].append(s)

        return list(grouped.values())

if __name__ == '__main__':
    print(Solution().groupAnagrams(["eat","tea","tan","ate","nat","bat"]))