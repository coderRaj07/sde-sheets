"""
Q18. Does a string exist in a matrix?  —  Backtracking, DFS on a grid  (LeetCode 79 "Word Search")
Reported: Smartsheet Software Engineer coding round (Glassdoor, seen via search snippets): "given a
string, determine if that string exists in a matrix", described as "as a sequence of adjacent
letters".

Question
    board = [["A","B","C","E"],
             ["S","F","C","S"],
             ["A","D","E","E"]]
    "ABCCED" -> True;  "SEE" -> True;  "ABCB" -> False (a cell can't be reused)
    Clarify: adjacent = up/down/left/right (ask about diagonals); can a cell be reused? (no)

Approach
    Try every cell as a start. DFS(r, c, i): the cell must equal word[i]; mark it visited
    (temporarily overwrite it), recurse into the 4 neighbours for i + 1, then restore it.
    Pruning that interviewers like:
      * if the word has more of some letter than the board, return False immediately;
      * if the last letter of the word is rarer on the board than the first, search the reversed
        word (fewer starting points).
    Follow-up: many words at once -> build a trie of the words and DFS once (LeetCode 212).

Complexity: O(R * C * 3^L) time (L = word length; 3 because you never step back), O(L) stack.
"""
from collections import Counter


def exist(board: list[list[str]], word: str) -> bool:
    if not word:
        return True
    rows, cols = len(board), len(board[0]) if board else 0
    have = Counter(ch for row in board for ch in row)
    need = Counter(word)
    if any(have[ch] < n for ch, n in need.items()):
        return False
    if have[word[0]] > have[word[-1]]:
        word = word[::-1]
    grid = [row[:] for row in board]

    def dfs(r: int, c: int, i: int) -> bool:
        if grid[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        saved, grid[r][c] = grid[r][c], "#"
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and dfs(nr, nc, i + 1):
                grid[r][c] = saved
                return True
        grid[r][c] = saved
        return False

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))


if __name__ == "__main__":
    b = [list("ABCE"), list("SFCS"), list("ADEE")]
    assert exist(b, "ABCCED") and exist(b, "SEE") and not exist(b, "ABCB")
    assert exist([["a"]], "a") and not exist([["a"]], "aa")
    assert not exist(b, "ZZZ") and exist(b, "")
    assert b[0][0] == "A"  # board restored / untouched
    print("q18 ok")
