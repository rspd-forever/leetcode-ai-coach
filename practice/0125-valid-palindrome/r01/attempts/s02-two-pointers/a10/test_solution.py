import json
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    "text,expected",
    [
        pytest.param("A man, a plan, a canal: Panama", True, id="example-palindrome"),
        pytest.param("race a car", False, id="example-not-palindrome"),
        pytest.param("", True, id="empty"),
        pytest.param("Z", True, id="single-uppercase"),
        pytest.param("...!?", True, id="punctuation-only"),
        pytest.param("!!!a!!!", True, id="one-valid-character"),
        pytest.param("!!!aba!!!", True, id="punctuated-palindrome"),
        pytest.param("a!!!a", True, id="matching-characters-around-punctuation"),
        pytest.param("a!!!b", False, id="mismatching-characters-around-punctuation"),
        pytest.param("a-A", True, id="ignore-case"),
        pytest.param("A1", False, id="uppercase-and-digit"),
        pytest.param("AB", False, id="distinct-uppercase"),
        pytest.param("Aba", True, id="mixed-case-palindrome"),
        pytest.param("12-21", True, id="numeric-palindrome"),
        pytest.param("0p", False, id="letter-and-digit"),
        pytest.param("z.Z.z", True, id="repeated-letter"),
        pytest.param("a!!a", True, id="middle-punctuation-after-matching-ends"),
        pytest.param("ab!!ba", True, id="middle-punctuation-after-two-matches"),
        pytest.param("a!b!b!a", True, id="alternating-letters-and-punctuation"),
        pytest.param("!a.b!", False, id="punctuation-between-nonmatching-letters"),
        pytest.param("!" * 200_000, True, id="limit-punctuation-only"),
        pytest.param("a" * 200_000, True, id="limit-palindrome"),
        pytest.param("a" * 199_999 + "B", False, id="limit-mismatch"),
    ],
)
def test_valid_palindrome(request, text, expected):
    program = (
        "import json, sys\n"
        "from solution import Solution\n"
        "print(json.dumps(Solution().isPalindrome(json.load(sys.stdin))))\n"
    )
    rendered = (
        repr(text)
        if len(text) <= 80
        else f"{text[:8]!r}…{text[-8:]!r}, length {len(text)}"
    )
    try:
        completed = subprocess.run(
            [sys.executable, "-c", program],
            input=json.dumps(text),
            text=True,
            capture_output=True,
            timeout=2,
            check=False,
        )
    except subprocess.TimeoutExpired:
        actual = "timeout"
    else:
        if completed.returncode:
            actual = f"error: {completed.stderr.strip().splitlines()[-1]}"
        else:
            actual = json.loads(completed.stdout)

    request.node.user_properties.extend(
        [
            ("input", rendered),
            ("expected", repr(expected)),
            ("actual", repr(actual)),
        ]
    )
    assert actual is expected
