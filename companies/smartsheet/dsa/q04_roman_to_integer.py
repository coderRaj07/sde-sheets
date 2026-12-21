"""
Q4. Roman to Integer  —  String, Mapping  (LeetCode 13)
Reported: Smartsheet Senior Software Engineer, Bangalore, November 2025, coding round
(LeetCode Discuss post 7326284): "Roman to Integer problem". No follow-ups were described.

Question
    Convert a Roman numeral (I=1, V=5, X=10, L=50, C=100, D=500, M=1000) to an int.
    Subtractive pairs: IV=4, IX=9, XL=40, XC=90, CD=400, CM=900.
    "MCMXCIV" -> 1994

Approach
    Walk left to right. If a symbol is smaller than the one after it, subtract it,
    otherwise add it.

Complexity: O(n) time, O(1) space.
Follow-up: Integer to Roman (greedy over the 13 value/symbol pairs) — included below.
"""
VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(s: str) -> int:
    total = 0
    for i, ch in enumerate(s):
        value = VALUES[ch]
        if i + 1 < len(s) and value < VALUES[s[i + 1]]:
            total -= value
        else:
            total += value
    return total


PAIRS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
         (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def int_to_roman(num: int) -> str:
    out = []
    for value, symbol in PAIRS:
        count, num = divmod(num, value)
        out.append(symbol * count)
    return "".join(out)


if __name__ == "__main__":
    assert roman_to_int("III") == 3
    assert roman_to_int("LVIII") == 58
    assert roman_to_int("MCMXCIV") == 1994
    assert all(roman_to_int(int_to_roman(n)) == n for n in range(1, 4000))
    print("q04 ok")
