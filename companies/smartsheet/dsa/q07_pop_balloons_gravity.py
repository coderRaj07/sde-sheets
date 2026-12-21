"""
Q7. Pop balloons in a matrix and apply gravity  —  Matrix, Flood fill, Simulation
Reported: Smartsheet onsite, 45-minute coding round (LeetCode Discuss post 1117988, March 2021). The
candidate said it is not on LeetCode and the gravity part caught them off guard.

Question (as reported)
    You are given a 3x3 matrix of balloons in 3 colours: Red = 1, Blue = 2, Green = 3.
    Your program is passed a row and a column. The balloon at that cell is popped together
    with its neighbours of the same colour (up, left, down, right) — keep spreading, so the
    whole connected group of that colour pops. Replace every popped balloon with 0.
    Then apply gravity: in every column the remaining balloons fall to the bottom and the
    empty cells (0) end up on top. Return the matrix.

Example (from the report)
    3 2 3            pop (1, 0), value 1        3 2 3        gravity        0 2 3
    1 3 1      ->    (1,0) and (2,0) pop   ->   0 3 1   ->               0 3 1
    1 2 2            (1,2) is not connected     0 2 2                     3 2 2

Clarify with the interviewer
    * Tapping an empty cell (0) does nothing.
    * A single balloon pops on its own (no minimum group size was stated).
    * Gravity fully compacts a column, even when 0s sit between balloons.
    * Works for any n x m, not just 3x3.

Approach
    1. Flood fill (BFS) from (row, col) over 4 neighbours with the same value; set them to 0.
       This is LeetCode 733 Flood Fill with new colour 0.
    2. Gravity per column with a write pointer starting at the bottom: copy every non-zero
       value down to the pointer, then fill the rest of the column with 0
       (the gravity step of LeetCode 723 Candy Crush).
    Follow-ups candidates discussed: repeated taps, only compacting columns that changed,
    popping only groups of size >= k, and chain reactions (Candy Crush).

Complexity: O(R*C) time for one tap; O(R*C) extra space for the BFS queue in the worst case.
"""
from collections import deque


def pop_and_drop(grid: list[list[int]], row: int, col: int) -> list[list[int]]:
    grid = [r[:] for r in grid]  # don't mutate the caller's matrix
    rows, cols = len(grid), len(grid[0])
    colour = grid[row][col]
    if colour == 0:
        return grid

    grid[row][col] = 0
    queue = deque([(row, col)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == colour:
                grid[nr][nc] = 0  # mark when enqueued so no cell is queued twice
                queue.append((nr, nc))

    apply_gravity(grid)
    return grid


def apply_gravity(grid: list[list[int]]) -> None:
    rows, cols = len(grid), len(grid[0])
    for c in range(cols):
        write = rows - 1
        for r in range(rows - 1, -1, -1):
            if grid[r][c] != 0:
                grid[write][c] = grid[r][c]
                write -= 1
        for r in range(write, -1, -1):
            grid[r][c] = 0


if __name__ == "__main__":
    matrix = [[3, 2, 3],
              [1, 3, 1],
              [1, 2, 2]]
    assert pop_and_drop(matrix, 1, 0) == [[0, 2, 3],
                                          [0, 3, 1],
                                          [3, 2, 2]]           # the reported example
    assert matrix[1][0] == 1                                    # input untouched
    assert pop_and_drop(matrix, 2, 1) == [[3, 0, 0],
                                          [1, 2, 3],
                                          [1, 3, 1]]           # (2,1),(2,2) pop; cols 1-2 fall
    assert pop_and_drop([[0, 1]], 0, 0) == [[0, 1]]             # empty cell: nothing happens
    # zeros sandwiched between balloons are fully compacted
    assert pop_and_drop([[1], [2], [1]], 1, 0) == [[0], [1], [1]]
    # whole connected group pops, not just direct neighbours
    assert pop_and_drop([[2, 2, 2], [1, 1, 2], [1, 1, 2]], 0, 0) == [[0, 0, 0], [1, 1, 0], [1, 1, 0]]
    print("q07 ok")
