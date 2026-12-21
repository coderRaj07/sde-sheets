"""
Q8. Return the digits of an integer as an array of characters  —  Number manipulation
Reported: listed in the original Smartsheet question compilation. No candidate report or question-bank
page for it could be found in December 2026, so treat it as unverified.

Question
    Given an integer n, return its digits as a list of single-character strings.
    1234 -> ['1','2','3','4'];  -506 -> ['-','5','0','6'];  0 -> ['0']
    Interviewers usually then say "do it without converting to a string".

Approach (no str())
    Repeated divmod by 10 gives digits from the right; collect them and reverse.
    chr(ord('0') + d) turns a digit into its character. Handle 0 and negatives.

Complexity: O(d) time and space, d = number of digits.
"""


def digits_as_chars(n: int) -> list[str]:
    if n == 0:
        return ["0"]
    sign = ["-"] if n < 0 else []
    n = abs(n)
    out: list[str] = []
    while n:
        n, d = divmod(n, 10)
        out.append(chr(ord("0") + d))
    return sign + out[::-1]


def digits_as_chars_simple(n: int) -> list[str]:
    return list(str(n))  # the one-liner — mention it, then do the manual version


if __name__ == "__main__":
    for n in (0, 7, 1234, -506, 10**18):
        assert digits_as_chars(n) == digits_as_chars_simple(n), n
    print("q08 ok")
