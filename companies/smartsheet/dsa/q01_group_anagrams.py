"""
Q1. Group Anagrams  —  HashMap, Strings  (LeetCode 49)
Reported: Smartsheet Senior Software Engineer, Bangalore, June 2025, 60-minute coding round
(LeetCode Discuss post 6968675). The interviewers asked the candidate to use an LLM-based tool to
get a solution, then write all the test cases (happy and unhappy paths), fold them into the AI's
solution, and explain the time and space complexity of each step.

Question
    Given an array of strings, group the words that are anagrams of each other.
    ["eat","tea","tan","ate","nat","bat"] -> [["eat","tea","ate"],["tan","nat"],["bat"]]

Approach
    Two words are anagrams iff they have the same letter counts. Use a key that is
    identical for all anagrams and put each word in the bucket for its key.
      * sorted(word) as key            -> O(n * k log k)
      * 26-letter count tuple as key   -> O(n * k)   (better for long words)

Complexity: O(n * k) time, O(n * k) space (n words, k = max word length).
Test cases to list (the round asked for these): empty list, one word, empty string "",
duplicates ("eat","eat"), words of different lengths, no anagrams at all, all anagrams,
upper/lower case ("Eat" vs "tea" — ask), non-letters / Unicode (the 26-count key breaks).
Follow-ups interviewers ask: Unicode input (use Counter / frozenset of items),
streaming input (keep the dict, emit groups at the end), very large input
(map-reduce: map word -> (key, word), reduce by key).
"""
from collections import defaultdict


def group_anagrams(words: list[str]) -> list[list[str]]:
    groups: dict[tuple[int, ...], list[str]] = defaultdict(list)
    for word in words:
        counts = [0] * 26
        for ch in word:
            counts[ord(ch) - ord("a")] += 1
        groups[tuple(counts)].append(word)
    return list(groups.values())


def group_anagrams_sorted_key(words: list[str]) -> list[list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for word in words:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


if __name__ == "__main__":
    norm = lambda gs: sorted(sorted(g) for g in gs)
    data = ["eat", "tea", "tan", "ate", "nat", "bat"]
    expected = [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
    assert norm(group_anagrams(data)) == expected
    assert norm(group_anagrams_sorted_key(data)) == expected
    assert group_anagrams([""]) == [[""]]
    assert group_anagrams([]) == []
    print("q01 ok")
