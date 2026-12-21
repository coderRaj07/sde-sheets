"""
Q21. Merge overlapping intervals  —  Sorting, Intervals  (LeetCode 56)
Reported: Prepfully lists "Merge Overlapping Intervals" as a Smartsheet Software Engineer coding
question (statement behind its paywall). Fits Smartsheet's product: merging busy time ranges on a
project schedule or Gantt chart.

Question
    [[1,3],[2,6],[8,10],[15,18]] -> [[1,6],[8,10],[15,18]]
    [[1,4],[4,5]] -> [[1,5]]   (touching intervals merge — confirm with the interviewer)

Approach
    Sort by start. Walk the list; if the current interval starts at or before the end of the last
    merged one, extend that end to max(ends); otherwise start a new merged interval.

Complexity: O(n log n) for the sort, O(n) for the scan; O(n) output.
"""


def merge(intervals: list[list[int]]) -> list[list[int]]:
    merged: list[list[int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


if __name__ == "__main__":
    assert merge([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
    assert merge([[1, 4], [4, 5]]) == [[1, 5]]
    assert merge([[1, 4], [2, 3]]) == [[1, 4]]
    assert merge([[5, 6], [1, 2]]) == [[1, 2], [5, 6]]
    assert merge([]) == []
    print("q21 ok")
