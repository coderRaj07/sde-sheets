"""
Q13. String Shift  —  String manipulation  (LeetCode 1427 "Perform String Shifts";
     related: LeetCode 796 "Rotate String")
Reported: Smartsheet interview-question collections.

Question
    Given s and a list of operations [direction, amount] (0 = shift left, 1 = shift
    right), return the final string.
    s="abc", shift=[[0,1],[1,2]] -> "cab"   (left 1: "bca", right 2: "cab")
    Related check asked in the same slot: can `goal` be obtained by shifting `s`?
    ("abcde", "cdeab") -> True

Approach
    Net the operations first: left = -amount, right = +amount; k = total mod n.
    A right shift by k is s[-k:] + s[:-k]. One slice instead of many rotations.
    Rotation check: len(s) == len(goal) and goal in s + s.

Complexity: O(n + m) time (m operations), O(n) for the new string.
"""


def string_shift(s: str, shift: list[list[int]]) -> str:
    if not s:
        return s
    net = sum(amount if direction == 1 else -amount for direction, amount in shift)
    k = net % len(s)  # Python % is always non-negative: left shifts become right shifts
    return s[-k:] + s[:-k] if k else s


def is_rotation(s: str, goal: str) -> bool:
    return len(s) == len(goal) and goal in s + s


if __name__ == "__main__":
    assert string_shift("abc", [[0, 1], [1, 2]]) == "cab"
    assert string_shift("abcdefg", [[1, 1], [1, 1], [0, 2], [1, 3]]) == "efgabcd"
    assert string_shift("ab", [[0, 4]]) == "ab"
    assert is_rotation("abcde", "cdeab")
    assert not is_rotation("abcde", "abced")
    print("q13 ok")
