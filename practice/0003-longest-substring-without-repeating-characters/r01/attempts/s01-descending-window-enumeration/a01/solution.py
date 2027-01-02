class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        s_len = len(s)
        max_len = len(set(s))
        for k in range(max_len,0,-1):
            for i in range(0, s_len - k + 1):
                if len(set(s[i:i+k])) == len(s[i:i+k]):
                    return k

if __name__ == '__main__':
    print(Solution().lengthOfLongestSubstring(s='abcabcbb'))


