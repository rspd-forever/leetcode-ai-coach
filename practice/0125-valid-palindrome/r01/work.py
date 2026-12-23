# Coach: Round r01, Attempt a10, Version v04; Submitted 2026-12-22 22:51:54-05:00; Active 38 min; Status: successful
# Write your approach and Python implementation here.
class Solution():
    def isPalindrome(self, s: str) -> bool:
        i, j = 0, len(s) - 1
        while i < j:
            x = str(s[i]).lower()
            y = str(s[j]).lower()
            while not str.isalnum(x) and (i < len(s)):
                i += 1
                x = str(s[i]).lower() if i < len(s) else ''
            while not str.isalnum(y) and (j >= 0):
                j -= 1
                y = str(s[j]).lower() if j >= 0 else ''
            if x != y:
                return False
            i += 1
            j -= 1
        return True


if __name__ == '__main__':
    print(Solution().isPalindrome(s='.aba'))





        
