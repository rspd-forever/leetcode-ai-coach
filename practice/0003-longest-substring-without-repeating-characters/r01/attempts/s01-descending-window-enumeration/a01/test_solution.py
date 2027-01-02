import pytest
from solution import Solution


@pytest.mark.parametrize("s,expected", [
    ("", 0), ("a", 1), ("abcabcbb", 3), ("bbbbb", 1),
    ("pwwkew", 3), ("abba", 2), ("abcdef", 6), ("a A!a", 4),
    ("aabbcc", 2), ("a" * 25000 + "b" * 25000, 2),
])
def test_longest(s, expected, request):
    actual = Solution().lengthOfLongestSubstring(s)
    request.node.user_properties.extend([
        ("input", repr(s) if len(s) < 100 else "'a' * 25000 + 'b' * 25000"),
        ("expected", repr(expected)), ("actual", repr(actual)),
    ])
    assert actual == expected
