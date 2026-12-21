"""
Q9. Swap two variables in a dictionary without declaring another variable
    —  HashMap, Python
Reported: Smartsheet Software Engineer guide on Interview Query (interviewquery.com/interview-guides/smartsheet-software-engineer): "Swap the values of a and b in the dictionary without declaring any other
variable."

Question
    d = {"a": 1, "b": 2}. Swap the values of keys "a" and "b" without a temp variable.
    Follow-up: swap keys and values of the whole dictionary.

Approach
    Python evaluates the right-hand side tuple first, then assigns left to right, so
    `d["a"], d["b"] = d["b"], d["a"]` swaps with no named temporary.
    For integers you can also show arithmetic or XOR swaps (classic C answer).
    Inverting a dict: {v: k for k, v in d.items()} — warn that duplicate values
    collide (last one wins) unless you group: {v: [keys...]}.

Complexity: O(1) for the swap; O(n) to invert.
"""
from collections import defaultdict


def swap_values(d: dict, k1, k2) -> dict:
    d[k1], d[k2] = d[k2], d[k1]
    return d


def swap_values_xor(d: dict, k1, k2) -> dict:
    """Only for ints, and only when k1 != k2 (x ^ x would zero the value)."""
    if k1 != k2:
        d[k1] ^= d[k2]
        d[k2] ^= d[k1]
        d[k1] ^= d[k2]
    return d


def swap_values_arith(d: dict, k1, k2) -> dict:
    if k1 != k2:
        d[k1] = d[k1] + d[k2]
        d[k2] = d[k1] - d[k2]
        d[k1] = d[k1] - d[k2]
    return d


def invert(d: dict) -> dict:
    return {v: k for k, v in d.items()}


def invert_grouped(d: dict) -> dict:
    out = defaultdict(list)
    for k, v in d.items():
        out[v].append(k)
    return dict(out)


if __name__ == "__main__":
    assert swap_values({"a": 1, "b": 2}, "a", "b") == {"a": 2, "b": 1}
    assert swap_values_xor({"a": 5, "b": 9}, "a", "b") == {"a": 9, "b": 5}
    assert swap_values_arith({"a": -3, "b": 7}, "a", "b") == {"a": 7, "b": -3}
    assert swap_values_xor({"a": 5}, "a", "a") == {"a": 5}
    assert invert({"a": 1, "b": 2}) == {1: "a", 2: "b"}
    assert invert_grouped({"a": 1, "b": 1, "c": 2}) == {1: ["a", "b"], 2: ["c"]}
    print("q09 ok")
