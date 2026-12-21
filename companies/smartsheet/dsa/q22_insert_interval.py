"""
Q22. Merge a new interval (insert interval)  —  Intervals  (LeetCode 57)
Reported: Prepfully lists "Merge a New Interval" as a Smartsheet Software Engineer coding question
(statement behind its paywall). It is the usual follow-up to Q21.

Question
    intervals are sorted and non-overlapping; insert new_interval and merge where needed.
    [[1,3],[6,9]], new [2,5] -> [[1,5],[6,9]]
    [[1,2],[3,5],[6,7],[8,10],[12,16]], new [4,8] -> [[1,2],[3,10],[12,16]]

Approach
    One pass, three phases: copy every interval that ends before the new one starts; merge every
    interval that overlaps it (start = min, end = max); append the merged interval and copy the rest.
    No sort needed because the input is already sorted.

Complexity: O(n) time, O(n) output.
"""


def insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]:
    out, i, n = [], 0, len(intervals)
    start, end = new_interval
    while i < n and intervals[i][1] < start:
        out.append(intervals[i])
        i += 1
    while i < n and intervals[i][0] <= end:
        start = min(start, intervals[i][0])
        end = max(end, intervals[i][1])
        i += 1
    out.append([start, end])
    out.extend(intervals[i:])
    return out


if __name__ == "__main__":
    assert insert([[1, 3], [6, 9]], [2, 5]) == [[1, 5], [6, 9]]
    assert insert([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]) == [[1, 2], [3, 10], [12, 16]]
    assert insert([], [5, 7]) == [[5, 7]]
    assert insert([[1, 5]], [6, 8]) == [[1, 5], [6, 8]]
    assert insert([[3, 5]], [1, 2]) == [[1, 2], [3, 5]]
    print("q22 ok")
