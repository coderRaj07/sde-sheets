"""
Q12. Find the First Non-Repeating Character in a String  —  HashMap, String
     (LeetCode 387)
Reported: Glassdoor Smartsheet reviews: "Find the first non-repeating character in a string of small
letters." Also in the Interview Query question bank.

Question
    Return the index of the first character that appears exactly once, or -1.
    "leetcode" -> 0;  "loveleetcode" -> 2;  "aabb" -> -1
    Follow-up: a stream of characters — return the first unique char so far after
    each new character.

Approach
    Pass 1 counts characters, pass 2 returns the first index with count 1.
    Stream version: count dict + a deque of candidates; pop from the front while the
    front's count > 1. Each char enters and leaves the deque once -> amortised O(1).

Complexity: O(n) time, O(alphabet) space.
"""
from collections import Counter, deque


def first_unique_char(s: str) -> int:
    counts = Counter(s)
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1


def first_unique_stream(stream: str) -> list[str]:
    """After each character, the first non-repeating char so far ('#' if none)."""
    counts: dict[str, int] = {}
    queue: deque[str] = deque()
    out = []
    for ch in stream:
        counts[ch] = counts.get(ch, 0) + 1
        if counts[ch] == 1:
            queue.append(ch)
        while queue and counts[queue[0]] > 1:
            queue.popleft()
        out.append(queue[0] if queue else "#")
    return out


if __name__ == "__main__":
    assert first_unique_char("leetcode") == 0
    assert first_unique_char("loveleetcode") == 2
    assert first_unique_char("aabb") == -1
    assert first_unique_char("") == -1
    assert first_unique_stream("aabc") == ["a", "#", "b", "b"]
    print("q12 ok")
