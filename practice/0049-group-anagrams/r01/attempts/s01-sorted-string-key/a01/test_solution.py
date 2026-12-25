import pytest

from solution import Solution


def normalize(groups):
    return sorted(tuple(sorted(group)) for group in groups)


@pytest.mark.parametrize(
    ("strs", "expected"),
    [
        (["eat", "tea", "tan", "ate", "nat", "bat"], [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]),
        ([""], [[""]]),
        (["a"], [["a"]]),
        (["ab", "ba", "ab", "b", ""], [["ab", "ba", "ab"], ["b"], [""]]),
        (["a" * 100, "".join(reversed("a" * 100)), "b" * 100], [["a" * 100, "".join(reversed("a" * 100))], ["b" * 100]]),
    ],
    ids=["example", "empty-string", "single-word", "duplicates-and-empty", "maximum-word-length"],
)
def test_group_anagrams(request, strs, expected):
    actual = Solution().groupAnagrams(strs)
    request.node.user_properties.extend(
        (("input", strs), ("expected", expected), ("actual", actual))
    )
    assert normalize(actual) == normalize(expected)


def test_many_words(request):
    strs = ["ab" if i % 2 == 0 else "ba" for i in range(10_000)]
    expected = [strs]
    actual = Solution().groupAnagrams(strs)
    request.node.user_properties.extend(
        (("input", f"10,000 words alternating 'ab' and 'ba'"), ("expected", "one group of 10,000 words"), ("actual", actual))
    )
    assert len(actual) == 1
    assert len(actual[0]) == 10_000
