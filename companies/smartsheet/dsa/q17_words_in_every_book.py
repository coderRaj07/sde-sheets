"""
Q17. Return all words that occur in every book in a library  —  Hashing, Set intersection
Reported: Smartsheet Senior Software Engineer coding round (Glassdoor, seen via search snippets):
"Given a library of books, write a function to return all words that occur in every book in the
library." The same loop's system design round was "Design a system that will build word clouds"
(HLD H9). Related: LeetCode 1002 "Find Common Characters" (same idea on characters).

Question
    library = {"A": "The cat sat.", "B": "the Cat ran", "C": "a cat and THE dog"} -> {"the", "cat"}
    Clarify: case-insensitive? punctuation? Do repeats matter (a word appearing twice in every
    book — return it twice, like LeetCode 1002)? What if the library is empty?

Approach
    Normalise each book into a set of words (lower-case, strip punctuation with a regex).
    Intersect the sets, starting from the SMALLEST set so every intersection stays small.
    Multiset version: Counter per book and the & operator keeps the minimum count.
    Scale follow-ups (what the interviewer pushes on for a senior role):
      * Books too big for memory: stream each book, build its word set on disk or in a
        key-value store; or map-reduce: map emits (word, book_id) once per book, reduce counts
        distinct books per word and keeps words whose count == number of books.
      * Early exit: once the running intersection is empty, stop.
      * Huge vocabulary: a Bloom filter per book to pre-filter before exact checks.

Complexity: O(total words) to build the sets; each intersection is O(size of the smaller set).
"""
import re
from collections import Counter
from functools import reduce

WORD = re.compile(r"[a-z0-9']+")


def words_of(text: str) -> list[str]:
    return WORD.findall(text.lower())


def common_words(library: dict[str, str]) -> set[str]:
    if not library:
        return set()
    sets = sorted((set(words_of(t)) for t in library.values()), key=len)
    result = sets[0]
    for s in sets[1:]:
        result &= s
        if not result:
            break
    return result


def common_words_with_counts(library: dict[str, str]) -> Counter:
    """Each word as many times as it appears in every book (LeetCode 1002 style)."""
    if not library:
        return Counter()
    return reduce(lambda a, b: a & b, (Counter(words_of(t)) for t in library.values()))


def common_words_mapreduce(library: dict[str, str]) -> set[str]:
    """The map-reduce shape: (word, book) pairs -> number of distinct books per word."""
    books_per_word = Counter()
    for book_id, text in library.items():  # map: emit each distinct word once per book
        for w in set(words_of(text)):
            books_per_word[w] += 1          # reduce: count books
    return {w for w, n in books_per_word.items() if n == len(library)}


if __name__ == "__main__":
    lib = {"A": "The cat sat. The end", "B": "the Cat ran; the cat!", "C": "a cat and THE dog, the end"}
    assert common_words(lib) == {"the", "cat"}
    assert common_words_mapreduce(lib) == {"the", "cat"}
    assert common_words_with_counts(lib) == Counter({"the": 2, "cat": 1})
    assert common_words({}) == set() and common_words({"x": "solo words"}) == {"solo", "words"}
    assert common_words({"x": "a b", "y": "c d"}) == set()
    print("q17 ok")
