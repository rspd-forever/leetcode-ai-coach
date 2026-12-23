# Write your approach and Python implementation here.
class Solution():
    def isPalindrome(self, s: str) -> bool:
        allowed = [
            "a", "b", "c", "d", "e", "f", "g", "h", "i", "j",
            "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
            "u", "v", "w", "x", "y", "z",
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
        ]
        i, j = 0, len(s) - 1
        while i < j:
            while (str(s[i]).lower() not in allowed) & (i < len(s)):
                i += 1
            while (str(s[j]).lower()) not in allowed  & (j > 0):
                j -= 1
            if s[i] != s[j]:
                return False
            i += 1
            j += 1
        return True





        
