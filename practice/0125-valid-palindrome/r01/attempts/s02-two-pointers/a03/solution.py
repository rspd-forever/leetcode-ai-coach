# Write your approach and Python implementation here.
class Solution():
    def isPalindrome(self, s: str) -> bool:
        allowed = [
            "a", "b", "c", "d", "e", "f", "g", "h", "i", "j",
            "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
            "u", "v", "w", "x", "y", "z",
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
        ]
        l, e = len(s) // 2, len(s) % 2
        i, j = 0, len(s) - 1
        while i < j:
            while s[i] not in allowed:
                i += 1
            while s[j] not in allowed:
                j += 1
            if s[i] != s[j]:
                return False
        return True





        
