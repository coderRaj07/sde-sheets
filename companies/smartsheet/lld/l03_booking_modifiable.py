"""
L3. Design a booking application with modifiable reservations  —  OOP, concurrency
Source: Smartsheet Senior Software Engineer, February 2026 (LLD of HLD H2/H7).

Question
    Courts can be booked for time ranges. Users book, modify (move/extend) and cancel;
    admins can override. Two users must never hold overlapping bookings on one court,
    even when requests race. A failed modification must leave the old booking intact.

Design
    * TimeRange (value object) with overlaps().
    * Booking (entity): id, court, user, range, status, version.
    * BookingRepository: in-memory here; in production a table with an exclusion
      constraint (see HLD H2) — the DB is the final guard.
    * BookingService: book / modify / cancel / admin_move. One lock **per court** (not a
      global lock) so different courts book in parallel. modify() checks the new range
      against every other active booking on that court and swaps atomically.
    * Optimistic concurrency: modify(expected_version) fails if someone changed the
      booking since the user loaded it.
    * Observers: NotificationListener gets BookingEvents (booked/moved/cancelled).
"""
from __future__ import annotations

import itertools
import threading
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import Enum
from typing import Callable


@dataclass(frozen=True)
class TimeRange:
    start: datetime
    end: datetime

    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")

    def overlaps(self, other: "TimeRange") -> bool:
        return self.start < other.end and other.start < self.end  # half-open [start, end)


class Status(Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


@dataclass
class Booking:
    id: int
    court_id: str
    user_id: str
    slot: TimeRange
    status: Status = Status.CONFIRMED
    version: int = 1
    history: list[str] = field(default_factory=list)


class ConflictError(Exception):
    pass


class StaleVersionError(Exception):
    pass


class BookingService:
    def __init__(self):
        self._bookings: dict[int, Booking] = {}
        self._by_court: dict[str, set[int]] = defaultdict(set)
        self._locks: dict[str, threading.Lock] = defaultdict(threading.Lock)
        self._ids = itertools.count(1)
        self._listeners: list[Callable[[str, Booking], None]] = []

    def subscribe(self, fn: Callable[[str, Booking], None]) -> None:
        self._listeners.append(fn)

    def _emit(self, event: str, b: Booking) -> None:
        for fn in self._listeners:
            fn(event, b)

    def _conflicts(self, court_id: str, slot: TimeRange, ignore_id: int | None = None) -> bool:
        return any(
            bid != ignore_id and self._bookings[bid].status is Status.CONFIRMED and self._bookings[bid].slot.overlaps(slot)
            for bid in self._by_court[court_id])

    def book(self, court_id: str, user_id: str, slot: TimeRange) -> Booking:
        with self._locks[court_id]:
            if self._conflicts(court_id, slot):
                raise ConflictError("slot taken")
            b = Booking(next(self._ids), court_id, user_id, slot)
            self._bookings[b.id] = b
            self._by_court[court_id].add(b.id)
        self._emit("booked", b)
        return b

    def modify(self, booking_id: int, user_id: str, new_slot: TimeRange, expected_version: int,
               new_court: str | None = None) -> Booking:
        b = self._bookings[booking_id]
        if b.user_id != user_id:
            raise PermissionError("not your booking")
        return self._move(b, new_slot, expected_version, new_court or b.court_id, by=user_id)

    def admin_move(self, booking_id: int, new_slot: TimeRange, reason: str, admin: str) -> Booking:
        b = self._bookings[booking_id]
        return self._move(b, new_slot, b.version, b.court_id, by=f"admin:{admin} ({reason})")

    def _move(self, b: Booking, new_slot: TimeRange, expected_version: int, court: str, by: str) -> Booking:
        # lock both courts in a fixed order to avoid deadlock when moving between courts
        courts = sorted({b.court_id, court})
        with self._locks[courts[0]], (self._locks[courts[1]] if len(courts) > 1 else _null()):
            if b.status is not Status.CONFIRMED:
                raise ConflictError("booking is cancelled")
            if b.version != expected_version:
                raise StaleVersionError("booking changed since you loaded it")
            if self._conflicts(court, new_slot, ignore_id=b.id):
                raise ConflictError("new slot taken")  # old booking untouched
            self._by_court[b.court_id].discard(b.id)
            b.history.append(f"{by}: {b.court_id} {b.slot.start:%H:%M} -> {court} {new_slot.start:%H:%M}")
            b.court_id, b.slot, b.version = court, new_slot, b.version + 1
            self._by_court[court].add(b.id)
        self._emit("moved", b)
        return b

    def cancel(self, booking_id: int, user_id: str) -> None:
        b = self._bookings[booking_id]
        with self._locks[b.court_id]:
            if b.user_id != user_id:
                raise PermissionError("not your booking")
            b.status, b.version = Status.CANCELLED, b.version + 1
        self._emit("cancelled", b)


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor

    t = lambda h, m=0: datetime(2026, 12, 21, h, m)
    svc = BookingService()
    events = []
    svc.subscribe(lambda e, b: events.append((e, b.id)))

    a = svc.book("court-1", "alice", TimeRange(t(18), t(19)))
    try:
        svc.book("court-1", "bob", TimeRange(t(18, 30), t(19, 30)))
        raise AssertionError("double booking")
    except ConflictError:
        pass
    b = svc.book("court-1", "bob", TimeRange(t(19), t(20)))   # touching ranges are fine
    try:
        svc.modify(a.id, "alice", TimeRange(t(19), t(20)), a.version)
        raise AssertionError("modify into a taken slot")
    except ConflictError:
        assert a.slot == TimeRange(t(18), t(19))                # old booking intact
    svc.modify(a.id, "alice", TimeRange(t(17), t(18)), a.version)
    try:
        svc.modify(a.id, "alice", TimeRange(t(16), t(17)), expected_version=1)
        raise AssertionError("stale version accepted")
    except StaleVersionError:
        pass
    svc.cancel(b.id, "bob")
    svc.book("court-1", "carol", TimeRange(t(19), t(20)))       # freed by cancel

    # race: 50 threads try the same slot, exactly one wins
    def attempt(i):
        try:
            svc.book("court-2", f"u{i}", TimeRange(t(10), t(11)))
            return 1
        except ConflictError:
            return 0
    with ThreadPoolExecutor(16) as pool:
        assert sum(pool.map(attempt, range(50))) == 1
    assert ("moved", a.id) in events
    print("l03 ok")
