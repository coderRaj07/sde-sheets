"""
Q2. Combination Sum — unlimited reuse  —  Backtracking  (LeetCode 39)
Reported: Smartsheet Senior Software Engineer, February 2026, DSA round (LeetCode Discuss post
7550997): "Given a set of numbers and a target value, return all possible ways to construct a set
whose sum equals the target. The same number can be used multiple times." The round focused on the
approach, edge cases, and time and space complexity.

Question
    Given DISTINCT positive integers `candidates` and a `target`, return all unique
    combinations whose sum is target. Each number may be used any number of times.
    candidates=[2,3,6,7], target=7 -> [[2,2,3],[7]]

Approach
    Backtrack over the sorted candidates. At index i you either take candidates[i]
    again (stay at i, because reuse is allowed) or move on. Starting every recursive
    call at index i (never going back) prevents duplicates like [2,3,2].
    Sorting lets us stop the loop as soon as a candidate exceeds the remainder.

Complexity: O(N^(T/M + 1)) time in the worst case (N candidates, T target,
M smallest candidate); O(T/M) recursion depth.
"""


def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates = sorted(candidates)
    result: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(path.copy())
            return
        for i in range(start, len(candidates)):
            value = candidates[i]
            if value > remaining:
                break  # sorted: every later value is larger too
            path.append(value)
            backtrack(i, remaining - value)  # i, not i + 1: reuse allowed
            path.pop()

    backtrack(0, target)
    return result


if __name__ == "__main__":
    assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
    assert combination_sum([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
    assert combination_sum([2], 1) == []
    print("q02 ok")
