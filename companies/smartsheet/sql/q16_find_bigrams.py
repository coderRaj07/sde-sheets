"""
Q16. Find bigrams  —  String processing (Python version; SQL in q16_find_bigrams.sql)
Reported: Smartsheet Software Engineer guide on Interview Query: "Write a function find_bigrams that
takes a sentence or paragraph of strings and returns a list of all its bigrams in order."

Question
    Lower-case the words and keep punctuation attached (as Interview Query's example does).
    "Have free hours and love children? Drive kids to school" ->
    [("have","free"), ("free","hours"), ("hours","and"), ("and","love"), ("love","children?"),
     ("children?","drive"), ("drive","kids"), ("kids","to"), ("to","school")]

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
    para = "Have free hours and love children? Drive kids to school, soccer practice and other activities"
    got = find_bigrams(para)
    assert len(got) == 14 and got[4] == ("love", "children?") and got[-1] == ("other", "activities")
    assert find_bigrams("one") == [] and find_bigrams("") == []
    assert find_ngrams("To be, or not to be.", 3)[0] == ("to", "be", "or")
    assert top_bigrams(["to be or", "to be"], 1) == [(("to", "be"), 2)]
    print("q16 ok")
