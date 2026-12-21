"""
Q20. Longest substring without repeating characters  —  Sliding window, HashMap  (LeetCode 3)
Reported: Glassdoor Smartsheet Software Engineer reviews (seen via search snippets) list "longest
substring without repeating characters" among the coding questions.

Question
    Return the length of the longest substring with all distinct characters.
    "abcabcbb" -> 3 ("abc");  "bbbbb" -> 1;  "pwwkew" -> 3 ("wke");  "" -> 0
    Follow-up: return the substring itself; at most k distinct characters (LeetCode 340).

Approach
    Sliding window [left, right]. Keep the last index of each character. When s[right] was seen
    inside the window, jump left to one past that index (never move left backwards). The window
    length right - left + 1 is a candidate at every step.

Complexity: O(n) time, O(min(n, alphabet)) space.
"""


def length_of_longest_substring(s: str) -> int:
    return len(longest_substring(s))


def longest_substring(s: str) -> str:
    last: dict[str, int] = {}
    left = best_start = best_len = 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        if right - left + 1 > best_len:
            best_start, best_len = left, right - left + 1
    return s[best_start:best_start + best_len]


def longest_with_k_distinct(s: str, k: int) -> int:
    counts: dict[str, int] = {}
    left = best = 0
    for right, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1
        while len(counts) > k:
            counts[s[left]] -= 1
            if counts[s[left]] == 0:
                del counts[s[left]]
            left += 1
        best = max(best, right - left + 1)
    return best


if __name__ == "__main__":
    for s, n in (("abcabcbb", 3), ("bbbbb", 1), ("pwwkew", 3), ("", 0), ("abba", 2), ("dvdf", 3)):
        assert length_of_longest_substring(s) == n, s
    assert longest_substring("pwwkew") == "wke"
    assert longest_with_k_distinct("eceba", 2) == 3
    print("q20 ok")
