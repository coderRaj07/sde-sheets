"""
Q5. Climbing Stairs  —  Dynamic Programming  (LeetCode 70)
Reported: Smartsheet interview-question collections.

Question
    You climb n stairs taking 1 or 2 steps at a time. How many distinct ways?
    n=2 -> 2 (1+1, 2);  n=3 -> 3 (1+1+1, 1+2, 2+1)

Approach
    ways(n) = ways(n-1) + ways(n-2): the last move was either a 1-step or a 2-step.
    That is Fibonacci; keep only the last two values.

Complexity: O(n) time, O(1) space.
Follow-ups: steps from a set S (ways(n) = sum ways(n-s)); min-cost climbing
(LeetCode 746); O(log n) with matrix exponentiation.
"""


def climb_stairs(n: int) -> int:
    prev, curr = 1, 1  # ways(0), ways(1)
    for _ in range(n - 1):
        prev, curr = curr, prev + curr
    return curr


def climb_stairs_steps(n: int, steps: list[int]) -> int:
    ways = [1] + [0] * n
    for i in range(1, n + 1):
        ways[i] = sum(ways[i - s] for s in steps if s <= i)
    return ways[n]


if __name__ == "__main__":
    assert [climb_stairs(n) for n in range(1, 7)] == [1, 2, 3, 5, 8, 13]
    assert climb_stairs_steps(4, [1, 2]) == 5
    assert climb_stairs_steps(4, [1, 2, 3]) == 7
    print("q05 ok")
