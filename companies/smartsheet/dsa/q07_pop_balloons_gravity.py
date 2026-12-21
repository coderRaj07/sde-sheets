"""
Q7. Pop balloons in a matrix and apply gravity  —  Matrix, Flood fill, Simulation
Reported: Smartsheet onsite (LeetCode Discuss post 1117988, older report).

Question (as reported, details normalised)
    A grid holds coloured balloons ('R', 'G', 'B', ...) and empty cells ('.').
    When the player pops the balloon at (r, c), that balloon and every balloon of the
    same colour connected to it up/down/left/right pops too. Then gravity applies:
    in every column the remaining balloons fall down to fill the empty cells.
    Return the grid after the pop and the gravity step.
    Common variant: a group only pops if it has at least `min_group` balloons
    (e.g. 3). Follow-up: keep going until no group can pop (chain reaction,
    "Candy Crush", LeetCode 723).

Approach
    1. BFS/DFS flood fill from (r, c) collecting same-coloured neighbours.
    2. If the group is big enough, set those cells to '.'.
    3. Gravity per column with a write pointer starting at the bottom: copy every
       balloon down to the pointer, then fill the rest of the column with '.'.

Complexity: O(R*C) for one pop (flood fill + gravity); O(R*C) extra for the queue.
Edge cases: clicking an empty cell, a group smaller than min_group, ragged input.
"""
from collections import deque

EMPTY = "."


def pop_and_drop(grid: list[list[str]], r: int, c: int, min_group: int = 1) -> list[list[str]]:
    grid = [row[:] for row in grid]  # do not mutate the caller's grid
    rows, cols = len(grid), len(grid[0])
    colour = grid[r][c]
    if colour == EMPTY:
        return grid

    seen = {(r, c)}
    queue = deque([(r, c)])
    while queue:
        cr, cc = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and grid[nr][nc] == colour:
                seen.add((nr, nc))
                queue.append((nr, nc))

    if len(seen) < min_group:
        return grid
    for pr, pc in seen:
        grid[pr][pc] = EMPTY
    apply_gravity(grid)
    return grid


def apply_gravity(grid: list[list[str]]) -> None:
    rows, cols = len(grid), len(grid[0])
    for c in range(cols):
        write = rows - 1
        for r in range(rows - 1, -1, -1):
            if grid[r][c] != EMPTY:
                grid[write][c] = grid[r][c]
                write -= 1
        for r in range(write, -1, -1):
            grid[r][c] = EMPTY


if __name__ == "__main__":
    g = [list("RGB"),
         list("RRB"),
         list("GRB")]
    # the 4 connected R's pop; the two G's fall to the bottom row
    assert pop_and_drop(g, 0, 0) == [list("..B"),
                                      list("..B"),
                                      list("GGB")]
    assert g[0][0] == "R"  # input untouched
    # group of 3 'B' pops only when min_group <= 3
    assert pop_and_drop(g, 0, 2, min_group=4) == g
    assert pop_and_drop(g, 0, 2, min_group=3) == [list("RG."), list("RR."), list("GR.")]
    assert pop_and_drop([list("..")], 0, 0) == [list("..")]
    print("q07 ok")
