# Write your approach and Python implementation here.
class Solution():
    def isPalindrome(self, s: str) -> bool:
        ss = [str(ch).lower() for ch in s if str.isalnum(ch)]
        i, j = 0, len(ss) - 1
        while i < j:
            if ss[i] != ss[j]:
                return False
            i += 1
            j -= 1
        return True


if __name__ == '__main__':
    print(Solution().isPalindrome(s='...!?'))





        
