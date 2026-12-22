# Coach: Round r01, Attempt a02, Version v01; Submitted 2026-12-21 22:00:14-05:00; Active 7 min; Status: successful
# Write your approach and Python implementation here.
class Solution():
    def isPalindrome(self, s: str) -> bool:
        allowed = [
            "a", "b", "c", "d", "e", "f", "g", "h", "i", "j",
            "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
            "u", "v", "w", "x", "y", "z",
            "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
        ]
        d1 = []
        for x in s:
            if (str(x).lower()) in allowed:
                d1.append(str(x).lower())

        d2 = d1[::-1]
        if d1 == d2:
            return True
        else:
            return False
