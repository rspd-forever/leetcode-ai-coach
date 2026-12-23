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
            x = str(s[i]).lower()
            y = str(s[j]).lower()
            while (x not in allowed) and (i < len(s)):
                i += 1
                x = str(s[i]).lower() if i < len(s) else ''
            while (y not in allowed) and (j >= 0):
                j -= 1
                y = str(s[j]).lower() if j >= 0 else ''
            if x != y:
                return False
            i += 1
            j -= 1
        return True


if __name__ == '__main__':
    print(Solution().isPalindrome(s='...!?'))





        
