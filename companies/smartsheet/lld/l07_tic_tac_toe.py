"""
L7. Design tic-tac-toe  —  OOP, game state, O(1) win check  (LeetCode 348 "Design Tic-Tac-Toe")
Reported: a candidate hired at Smartsheet said the onsite "system designs were all coding… it was a
LLD, design tic-tac-toe type and design a data structure" (comment on LeetCode Discuss post 1117988,
2021–2022; exact questions withheld under NDA). This is the standard version of that question.

Question
    Design an n x n tic-tac-toe game for two players. move(row, col, player) places the player's
    mark and returns the winner (1 or 2) or 0 if nobody has won yet. Reject illegal moves.
    Follow-ups: k-in-a-row on a bigger board (Gomoku), undo, an API for two remote players.

Design
    * Game: board, current player, status (IN_PROGRESS / WON / DRAW), move history (for undo).
    * O(1) win check: keep a running sum per row, per column and for both diagonals; player 1 adds
      +1, player 2 adds -1. A line whose sum reaches +n or -n is a win — no board scan per move.
    * Validation: inside the board, cell empty, right player's turn, game not over.
    * Undo pops the last move and reverses the sums.
    * Separation: the Game holds rules and state; a renderer or an API layer sits outside it.

Complexity: move and undo O(1) time; O(n^2) space for the board (O(n) for the sums alone).
"""
from __future__ import annotations

from enum import Enum


class Status(Enum):
    IN_PROGRESS = "in_progress"
    WON = "won"
    DRAW = "draw"


class IllegalMove(ValueError):
    pass


class TicTacToe:
    def __init__(self, n: int = 3):
        self.n = n
        self.board = [[0] * n for _ in range(n)]
        self.rows = [0] * n
        self.cols = [0] * n
        self.diag = 0
        self.anti = 0
        self.turn = 1
        self.status = Status.IN_PROGRESS
        self.winner = 0
        self.history: list[tuple[int, int, int]] = []

    def _apply(self, row: int, col: int, delta: int) -> None:
        self.rows[row] += delta
        self.cols[col] += delta
        if row == col:
            self.diag += delta
        if row + col == self.n - 1:
            self.anti += delta

    def move(self, row: int, col: int, player: int) -> int:
        if self.status is not Status.IN_PROGRESS:
            raise IllegalMove("game is over")
        if player != self.turn:
            raise IllegalMove(f"it is player {self.turn}'s turn")
        if not (0 <= row < self.n and 0 <= col < self.n) or self.board[row][col]:
            raise IllegalMove("cell is outside the board or taken")
        self.board[row][col] = player
        delta = 1 if player == 1 else -1
        self._apply(row, col, delta)
        self.history.append((row, col, player))
        target = delta * self.n
        if target in (self.rows[row], self.cols[col], self.diag, self.anti):
            self.status, self.winner = Status.WON, player
        elif len(self.history) == self.n * self.n:
            self.status = Status.DRAW
        self.turn = 2 if player == 1 else 1
        return self.winner

    def undo(self) -> None:
        if not self.history:
            raise IllegalMove("nothing to undo")
        row, col, player = self.history.pop()
        self.board[row][col] = 0
        self._apply(row, col, -1 if player == 1 else 1)
        self.turn, self.status, self.winner = player, Status.IN_PROGRESS, 0


if __name__ == "__main__":
    g = TicTacToe(3)
    for r, c, p in ((0, 0, 1), (0, 2, 2), (2, 2, 1), (1, 1, 2)):
        assert g.move(r, c, p) == 0
    assert g.move(2, 1, 1) == 0
    assert g.move(2, 0, 2) == 2 and g.status is Status.WON      # anti-diagonal (0,2),(1,1),(2,0)
    try:
        g.move(1, 0, 1)
        raise AssertionError("move after game over")
    except IllegalMove:
        pass
    g.undo()
    assert g.status is Status.IN_PROGRESS and g.turn == 2
    draw = TicTacToe(3)
    for r, c, p in ((0, 0, 1), (0, 1, 2), (0, 2, 1), (1, 1, 2), (1, 0, 1), (1, 2, 2), (2, 1, 1), (2, 0, 2), (2, 2, 1)):
        draw.move(r, c, p)
    assert draw.status is Status.DRAW and draw.winner == 0
    for bad in ((1, 1, 1), (0, 0, 2)):
        t = TicTacToe(3)
        t.move(0, 0, 1)
        try:
            t.move(*bad)
            raise AssertionError("illegal move accepted")
        except IllegalMove:
            pass
    big = TicTacToe(5)
    for i in range(4):
        big.move(i, 0, 1)
        big.move(i, 4, 2)
    assert big.move(4, 0, 1) == 1                                 # column on a 5x5 board
    print("l07 ok")
