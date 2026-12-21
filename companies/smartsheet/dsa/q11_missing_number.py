"""
Q11. Find the Missing Number  —  Array, Math  (LeetCode 268)
Reported: Interview Query question bank (listed for Smartsheet): "You have an array of integers, nums
of length n spanning 0 to n with one missing. Write a function missing_number that returns the
missing number in the array. Complexity of O(n) required."

Question
    nums contains n distinct numbers from the range [0, n]. Return the one missing.
    [0,1,2,4,5] -> 3;  [3,0,1] -> 2;  [9,6,4,2,3,5,7,0,1] -> 8

Approach
    Gauss: expected sum n(n+1)/2 minus actual sum. (Python ints do not overflow;
    in Java/C++ mention overflow and prefer XOR.)
    XOR: x ^ x = 0, so XOR of all indices 0..n and all values leaves the missing one.
    Follow-ups: two missing numbers (sum + sum of squares, or XOR partition);
    numbers 1..n with one duplicate and one missing (LeetCode 645).

Complexity: O(n) time, O(1) space.
"""


def missing_number(nums: list[int]) -> int:
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)


def missing_number_xor(nums: list[int]) -> int:
    result = len(nums)
    for i, v in enumerate(nums):
        result ^= i ^ v
    return result


if __name__ == "__main__":
    for nums, exp in (([0, 1, 2, 4, 5], 3), ([3, 0, 1], 2), ([0, 1], 2), ([9, 6, 4, 2, 3, 5, 7, 0, 1], 8), ([1], 0)):
        assert missing_number(nums) == exp
        assert missing_number_xor(nums) == exp
    print("q11 ok")
