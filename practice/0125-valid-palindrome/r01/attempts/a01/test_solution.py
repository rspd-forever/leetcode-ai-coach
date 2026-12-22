import pytest
from solution import Solution


@pytest.mark.parametrize(
    "text,expected",
    [
        pytest.param("A man, a plan, a canal: Panama", True, id="example-palindrome"),
        pytest.param("race a car", False, id="example-not-palindrome"),
        pytest.param(" ", True, id="filtered-empty"),
        pytest.param("Z", True, id="single-uppercase"),
        pytest.param("...!?", True, id="punctuation-only"),
        pytest.param("a-A", True, id="ignore-case"),
        pytest.param("A1", False, id="uppercase-must-count"),
        pytest.param("AB", False, id="distinct-uppercase"),
        pytest.param("Aba", True, id="mixed-case-palindrome"),
        pytest.param("12-21", True, id="numeric-palindrome"),
        pytest.param("0p", False, id="letter-and-digit"),
        pytest.param("z.Z.z", True, id="repeated-letter"),
        pytest.param("!" * 200_000, True, id="limit-filtered-empty"),
        pytest.param("a" * 200_000, True, id="limit-palindrome"),
        pytest.param("a" * 199_999 + "B", False, id="limit-uppercase-mismatch"),
    ],
)
def test_valid_palindrome(request, text, expected):
    actual = Solution().isPalindrome(text)
    rendered = repr(text) if len(text) <= 80 else f"{text[:8]!r}…{text[-8:]!r}, length {len(text)}"
    request.node.user_properties.extend([
        ("input", rendered),
        ("expected", repr(expected)),
        ("actual", repr(actual)),
    ])
    assert actual is expected
