"""
Q13. String Shift  —  String manipulation (LeetCode 796 "Rotate String"; related LeetCode 1427)
Reported: Smartsheet Software Engineer guide on Interview Query: "Given two strings A and B, write a
function can_shift to return whether or not A can be shifted some number of places to get B."

Question
    can_shift("abcde", "cdeab") -> True
    can_shift("abc", "acb") -> False
    Related follow-up: apply a list of shift operations [direction, amount] (0 = left, 1 = right)
    to a string and return the result (LeetCode 1427).

Approach
    Every rotation of A is a substring of A + A. So A can be shifted into B exactly when the two
    have the same length and B occurs in A + A. Say why the length check matters:
    can_shift("ab", "a") would wrongly be True without it.
    Without the doubling trick: try each shift k and compare A[k:] + A[:k] with B — O(n^2).
    For the shift-operations follow-up, net the amounts first (left = -amount, right = +amount),
    then one slice: a right shift by k is s[-k:] + s[:-k].

Complexity: O(n) average with Python's substring search (O(n) worst case with KMP); O(n) space.
"""


def can_shift(a: str, b: str) -> bool:
    return len(a) == len(b) and b in a + a


def can_shift_bruteforce(a: str, b: str) -> bool:
    if len(a) != len(b):
        return False
    return any(a[k:] + a[:k] == b for k in range(max(1, len(a))))


def apply_shifts(s: str, shift: list[list[int]]) -> str:
    if not s:
        return s
    net = sum(amount if direction == 1 else -amount for direction, amount in shift)
    k = net % len(s)  # Python's % is never negative, so left shifts become right shifts
    return s[-k:] + s[:-k] if k else s


if __name__ == "__main__":
    assert can_shift("abcde", "cdeab")
    assert not can_shift("abc", "acb")
    assert not can_shift("ab", "a")
    assert can_shift("", "")
    for a, b in (("aab", "aba"), ("abcd", "dabc"), ("abcd", "abdc"), ("aaaa", "aaaa")):
        assert can_shift(a, b) == can_shift_bruteforce(a, b)
    assert apply_shifts("abc", [[0, 1], [1, 2]]) == "cab"
    assert apply_shifts("abcdefg", [[1, 1], [1, 1], [0, 2], [1, 3]]) == "efgabcd"
    print("q13 ok")
