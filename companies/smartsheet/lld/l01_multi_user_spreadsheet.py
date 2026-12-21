"""
L1. Design a multi-user spreadsheet (low-level design)  —  OOP, graphs, concurrency
Source: Smartsheet interview reports (LLD version of HLD H5).

Question
    Design the classes for a spreadsheet that several users edit at once: cells hold
    values or formulas (=A1+B2, =SUM(A1:A3)); changing a cell recomputes dependants;
    cycles are rejected; concurrent edits to the same cell are resolved predictably.

Design
    * CellRef        — immutable (col, row) address, parses "B12".
    * Cell           — raw input, computed value, version.
    * Sheet          — cells + dependency graph (deps: cell -> cells it reads;
                       dependants: cell -> cells that read it).
    * FormulaParser  — turns "=A1+SUM(B1:B3)" into referenced cells + an evaluator
                       (kept tiny here: +, -, *, / and SUM over ranges).
    * Edit / apply   — every edit carries base_version; the sheet applies edits in the
                       order a single sequencer (the server) gives them, so all
                       clients converge. A stale base_version on the same cell is a
                       conflict: last-writer-wins by server order, but the caller is told.
    Recalculation: after a set, recompute dependants in topological order (Kahn).
    Cycle check: before accepting a formula, DFS from the new dependencies looking for
    the edited cell.
    Thread safety: one lock per sheet (single-writer sequencer); readers get snapshots.

Complexity: set = O(affected cells + edges) for recalculation.
"""
from __future__ import annotations

import re
import threading
from collections import defaultdict, deque
from dataclasses import dataclass, field

REF = re.compile(r"\b([A-Z]+)(\d+)\b")
RANGE = re.compile(r"\b([A-Z]+\d+):([A-Z]+\d+)\b")


@dataclass(frozen=True, order=True)
class CellRef:
    col: int
    row: int

    @staticmethod
    def parse(text: str) -> "CellRef":
        m = re.fullmatch(r"([A-Z]+)(\d+)", text)
        if not m:
            raise ValueError(f"bad cell {text}")
        col = 0
        for ch in m.group(1):
            col = col * 26 + (ord(ch) - 64)
        return CellRef(col, int(m.group(2)))

    def __str__(self) -> str:
        n, letters = self.col, ""
        while n:
            n, r = divmod(n - 1, 26)
            letters = chr(65 + r) + letters
        return f"{letters}{self.row}"


@dataclass
class Cell:
    raw: str = ""
    value: float | str | None = None
    version: int = 0


class CycleError(ValueError):
    pass


def expand_ranges(expr: str) -> str:
    def repl(m: re.Match) -> str:
        a, b = CellRef.parse(m.group(1)), CellRef.parse(m.group(2))
        cells = [str(CellRef(c, r)) for c in range(a.col, b.col + 1) for r in range(a.row, b.row + 1)]
        return ",".join(cells)
    return RANGE.sub(repl, expr)


def references(formula: str) -> set[CellRef]:
    return {CellRef.parse(m.group(0)) for m in REF.finditer(expand_ranges(formula))}


@dataclass
class EditResult:
    accepted: bool
    conflict: bool
    version: int


@dataclass
class Sheet:
    cells: dict[CellRef, Cell] = field(default_factory=lambda: defaultdict(Cell))
    deps: dict[CellRef, set[CellRef]] = field(default_factory=lambda: defaultdict(set))
    dependants: dict[CellRef, set[CellRef]] = field(default_factory=lambda: defaultdict(set))
    seq: int = 0
    _lock: threading.Lock = field(default_factory=threading.Lock)

    # ---- public API -------------------------------------------------------------
    def set(self, ref: str, raw: str, base_version: int | None = None) -> EditResult:
        with self._lock:  # single writer: the lock order *is* the server order
            target = CellRef.parse(ref)
            cell = self.cells[target]
            conflict = base_version is not None and base_version != cell.version
            new_deps = references(raw[1:]) if raw.startswith("=") else set()
            if self._creates_cycle(target, new_deps):
                raise CycleError(f"{ref} would create a cycle")
            for d in self.deps[target]:
                self.dependants[d].discard(target)
            self.deps[target] = new_deps
            for d in new_deps:
                self.dependants[d].add(target)
            self.seq += 1
            cell.raw, cell.version = raw, self.seq
            self._recalculate(target)
            return EditResult(True, conflict, cell.version)

    def get(self, ref: str):
        return self.cells[CellRef.parse(ref)].value

    # ---- internals ----------------------------------------------------------------
    def _creates_cycle(self, target: CellRef, new_deps: set[CellRef]) -> bool:
        stack, seen = list(new_deps), set()
        while stack:
            cur = stack.pop()
            if cur == target:
                return True
            if cur not in seen:
                seen.add(cur)
                stack.extend(self.deps.get(cur, ()))
        return False

    def _recalculate(self, start: CellRef) -> None:
        # collect everything downstream of start, then evaluate in topological order
        affected, queue = {start}, deque([start])
        while queue:
            for nxt in self.dependants.get(queue.popleft(), ()):
                if nxt not in affected:
                    affected.add(nxt)
                    queue.append(nxt)
        indegree = {c: sum(1 for d in self.deps[c] if d in affected) for c in affected}
        ready = deque(c for c, k in indegree.items() if k == 0)
        while ready:
            c = ready.popleft()
            self._evaluate(c)
            for nxt in self.dependants.get(c, ()):
                if nxt in affected:
                    indegree[nxt] -= 1
                    if indegree[nxt] == 0:
                        ready.append(nxt)

    def _evaluate(self, ref: CellRef) -> None:
        cell = self.cells[ref]
        if not cell.raw.startswith("="):
            try:
                cell.value = float(cell.raw) if cell.raw else None
            except ValueError:
                cell.value = cell.raw
            return
        expr = expand_ranges(cell.raw[1:]).replace("SUM(", "_sum(")
        expr = REF.sub(lambda m: f"_v('{m.group(0)}')", expr)
        env = {"_v": lambda r: self.cells[CellRef.parse(r)].value or 0,
               "_sum": lambda *xs: sum(xs), "__builtins__": {}}
        try:
            cell.value = eval(expr, env)  # demo only: a real parser builds an AST
        except ZeroDivisionError:
            cell.value = "#DIV/0!"


if __name__ == "__main__":
    s = Sheet()
    s.set("A1", "10")
    s.set("A2", "5")
    s.set("B1", "=A1+A2")
    s.set("C1", "=SUM(A1:A2)*2")
    assert s.get("B1") == 15 and s.get("C1") == 30
    s.set("A1", "20")  # dependants recompute
    assert s.get("B1") == 25 and s.get("C1") == 50
    try:
        s.set("A1", "=C1")
        raise AssertionError("cycle not detected")
    except CycleError:
        pass
    v = s.cells[CellRef.parse("A2")].version
    s.set("A2", "7", base_version=v)                 # user X, up to date
    r = s.set("A2", "9", base_version=v)             # user Y, stale -> flagged
    assert r.conflict and s.get("A2") == 9 and s.get("B1") == 29
    assert str(CellRef.parse("AB12")) == "AB12"
    print("l01 ok")
