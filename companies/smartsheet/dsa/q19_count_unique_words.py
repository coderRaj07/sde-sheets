"""
Q19. Count unique words in an array  —  Hashing
Reported: Smartsheet Software Engineer, live paired coding challenge after the pre-screen (Glassdoor,
seen via search snippets): "Live Code Challenge (paired), count unique words in an array." A
3-hour loop followed.

Question
    words = ["apple", "Banana", "apple", "cherry", "banana!"]
    Clarify first — "unique" has two meanings, and the paired format rewards asking:
      * distinct words: how many different words appear?            -> 3  (apple, banana, cherry)
      * words that appear exactly once?                             -> 1  (cherry)
    Also: case-insensitive? strip punctuation? Return counts per word?

Approach
    Normalise (lower-case, strip punctuation), then a set for distinct words, or a Counter for
    "appears exactly once" and for per-word counts. Talk through tests as you go (paired round):
    empty array, all the same, mixed case, punctuation, empty strings, very large input
    (stream it; for approximate distinct counts at scale use HyperLogLog).

Complexity: O(total characters) time, O(distinct words) space.
"""
import re
from collections import Counter


def normalise(word: str) -> str:
    return re.sub(r"[^\w']", "", word.lower())


def count_distinct(words: list[str]) -> int:
    return len({w for w in map(normalise, words) if w})


def count_exactly_once(words: list[str]) -> int:
    counts = Counter(w for w in map(normalise, words) if w)
    return sum(1 for n in counts.values() if n == 1)


def word_counts(words: list[str]) -> dict[str, int]:
    return dict(Counter(w for w in map(normalise, words) if w))


if __name__ == "__main__":
    words = ["apple", "Banana", "apple", "cherry", "banana!"]
    assert count_distinct(words) == 3
    assert count_exactly_once(words) == 1
    assert word_counts(words) == {"apple": 2, "banana": 2, "cherry": 1}
    assert count_distinct([]) == 0 and count_distinct(["", "!!"]) == 0
    print("q19 ok")
