"""
Q16. Find bigrams  —  String processing (Python version; SQL in q16_find_bigrams.sql)
Source: Smartsheet Software Engineer question collection (Interview Query).

Question
    Return all bigrams of a sentence as lower-case tuples.
    "Have free hours and love children" ->
    [("have","free"),("free","hours"),("hours","and"),("and","love"),("love","children")]

Approach
    Lower-case, split on whitespace, zip the list with itself shifted by one.
    Follow-ups: strip punctuation (re.findall(r"[a-z']+", text)); n-grams of any n
    (zip(*(words[i:] for i in range(n)))); most common bigrams (Counter).

Complexity: O(w) time and space for w words.
"""
import re
from collections import Counter


def find_bigrams(sentence: str) -> list[tuple[str, str]]:
    words = sentence.lower().split()
    return list(zip(words, words[1:]))


def find_ngrams(sentence: str, n: int) -> list[tuple[str, ...]]:
    words = re.findall(r"[a-z0-9']+", sentence.lower())
    return list(zip(*(words[i:] for i in range(n))))


def top_bigrams(texts: list[str], k: int) -> list[tuple[tuple[str, str], int]]:
    counts = Counter(b for t in texts for b in find_bigrams(t))
    return counts.most_common(k)


if __name__ == "__main__":
    assert find_bigrams("Have free hours and love children") == [
        ("have", "free"), ("free", "hours"), ("hours", "and"), ("and", "love"), ("love", "children")]
    assert find_bigrams("one") == [] and find_bigrams("") == []
    assert find_ngrams("To be, or not to be.", 3)[0] == ("to", "be", "or")
    assert top_bigrams(["to be or", "to be"], 1) == [(("to", "be"), 2)]
    print("q16 ok")
