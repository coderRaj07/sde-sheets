"""
Q3. Combination Sum — each number usable only as many times as it occurs
    —  Backtracking + frequency map  (LeetCode 40, "Combination Sum II")
Reported: follow-up to Q2 in a Smartsheet coding round (LeetCode Discuss).

Question
    `candidates` may contain duplicates. Each element may be used at most once, so a
    value can appear in a combination at most as many times as it occurs in the input.
    Return all UNIQUE combinations that sum to target.
    candidates=[10,1,2,7,6,1,5], target=8 -> [[1,1,6],[1,2,5],[1,7],[2,6]]

Approach A (frequency map — what the interviewer hinted at)
    Count each distinct value. For each distinct value choose how many copies to take
    (0..count) and recurse on the next distinct value. Duplicates are impossible
    because each distinct value is decided exactly once.

Approach B (sort + skip duplicates)
    Sort; in the loop skip candidates[i] if i > start and it equals candidates[i-1];
    recurse with i + 1 (no reuse).

Complexity: O(2^n) worst case; the frequency version is O(prod(count_v + 1)).
"""
from collections import Counter


def combination_sum_freq(candidates: list[int], target: int) -> list[list[int]]:
    freq = sorted(Counter(candidates).items())  # [(value, count), ...]
    result: list[list[int]] = []
    path: list[int] = []

    def backtrack(idx: int, remaining: int) -> None:
        if remaining == 0:
            result.append(path.copy())
            return
        if idx == len(freq) or freq[idx][0] > remaining:
            return
        value, count = freq[idx]
        # take k copies of `value`, k from max possible down to 0 keeps output sorted
        max_take = min(count, remaining // value)
        for k in range(max_take, -1, -1):
            path.extend([value] * k)
            backtrack(idx + 1, remaining - k * value)
            del path[len(path) - k:]

    backtrack(0, target)
    return sorted(result)


def combination_sum_ii(candidates: list[int], target: int) -> list[list[int]]:
    candidates = sorted(candidates)
    result: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            result.append(path.copy())
            return
        for i in range(start, len(candidates)):
            if i > start and candidates[i] == candidates[i - 1]:
                continue  # same value at the same depth -> duplicate combination
            if candidates[i] > remaining:
                break
            path.append(candidates[i])
            backtrack(i + 1, remaining - candidates[i])
            path.pop()

    backtrack(0, target)
    return result


if __name__ == "__main__":
    exp = [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]
    assert combination_sum_freq([10, 1, 2, 7, 6, 1, 5], 8) == exp
    assert combination_sum_ii([10, 1, 2, 7, 6, 1, 5], 8) == exp
    assert combination_sum_freq([2, 5, 2, 1, 2], 5) == [[1, 2, 2], [5]]
    assert combination_sum_ii([2, 5, 2, 1, 2], 5) == [[1, 2, 2], [5]]
    print("q03 ok")
