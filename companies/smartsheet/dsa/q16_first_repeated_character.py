"""
Q16. Return the first character in a string which is repeated  —  HashSet, Strings
     (LeetCode 2351 "First Letter to Appear Twice")
Reported: Smartsheet phone screen (LeetCode Discuss post 634272, May 2020, candidate with 10 years'
experience who got an offer): "return the first character in string which is repeated", plus
questions about experience. The onsite coding round in the same loop was an easy string problem
"with follow up on how to handle unicode characters and few testing scenarios".

Question
    Return the first character whose second occurrence comes earliest; return None if no character
    repeats.
    "abccbaacz" -> "c"   (c is seen again at index 3, before b at 4 and a at 5)
    "abcd" -> None
    Clarify: "first repeated" can also mean "the earliest character (by first position) that
    appears more than once" -> "a" for the example above. Both are below.

Approach
    Scan once with a set of seen characters; the first character already in the set is the answer.
    Other reading: count everything, then return the first character with count > 1.
    Unicode follow-up: Python str is a sequence of code points, so the set works for any language,
    but a user-perceived character (an emoji with a skin tone, "é" written as e + accent) can span
    several code points — normalise with unicodedata.normalize("NFC", s) and, if needed, iterate
    grapheme clusters. Never assume 26 letters or a 256-slot array.
    Test scenarios: empty string, one character, no repeats, all the same, repeat at the end,
    upper vs lower case, spaces and punctuation, accented and emoji input.

Complexity: O(n) time, O(k) space for k distinct characters.
"""
import unicodedata
from collections import Counter


def first_repeated_char(s: str):
    seen = set()
    for ch in unicodedata.normalize("NFC", s):
        if ch in seen:
            return ch
        seen.add(ch)
    return None


def earliest_char_that_repeats(s: str):
    s = unicodedata.normalize("NFC", s)
    counts = Counter(s)
    return next((ch for ch in s if counts[ch] > 1), None)


if __name__ == "__main__":
    assert first_repeated_char("abccbaacz") == "c"
    assert earliest_char_that_repeats("abccbaacz") == "a"
    assert first_repeated_char("abcd") is None and first_repeated_char("") is None
    assert first_repeated_char("aa") == "a"
    assert first_repeated_char("Aa") is None              # case-sensitive unless told otherwise
    assert first_repeated_char("café café") == "c"  # NFC makes both "é" equal
    assert first_repeated_char("éé") == "é"     # decomposed é == composed é after NFC
    assert first_repeated_char("🙂x🙂") == "🙂"
    print("q16 ok")
