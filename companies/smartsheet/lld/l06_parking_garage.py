"""
L6. Create an OOD diagram to represent a parking garage  —  OOP, design patterns
Reported: Smartsheet Senior Software Engineer, design round (Glassdoor, seen via search snippets):
"Create an OOD diagram to represent a parking garage."

Question
    Model a multi-level parking garage: vehicles of different sizes park in spots that fit them,
    the garage issues a ticket at entry, charges at exit, and shows how many spots are free.

Clarify first
    * Vehicle types: motorcycle, car, van/truck. Spot sizes: small, compact, large.
      A smaller vehicle may use a bigger spot; a bigger vehicle never uses a smaller one.
    * Several levels, several entry and exit gates; pricing per hour; lost-ticket fee.

Class diagram (in words — draw these boxes and arrows)
    Garage 1──* Level 1──* Spot            Garage 1──* Gate (entry/exit)
    Vehicle <|── Motorcycle, Car, Van      Spot ──0..1 Vehicle
    Ticket ──1 Vehicle, ──1 Spot           Garage ──1 PricingStrategy (Strategy pattern)
    SpotSize / VehicleSize enums           Garage ──1 SpotAllocator  (Strategy: nearest first)
    Garage uses a lock (or per-level locks) so two gates never assign the same spot.

Key decisions to say out loud
    * Size compatibility lives in one place (VehicleSize <= SpotSize), not in if/else chains.
    * Free spots are kept per size in ordered sets/heaps so "find a spot" is O(log n), not a scan.
    * PricingStrategy is swappable (hourly, flat night rate, weekend) — open/closed principle.
    * Ticket ids are unique; exit computes the fee from entry time; idempotent exit.
    * Concurrency: two gates parking at once must not take the same spot -> lock around
      allocate/release (in a real system, a DB row update WHERE status='FREE').
"""
from __future__ import annotations

import heapq
import itertools
import math
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import IntEnum


class Size(IntEnum):
    SMALL = 1    # motorcycle
    COMPACT = 2  # car
    LARGE = 3    # van / truck


@dataclass(frozen=True)
class Vehicle:
    plate: str
    size: Size


def motorcycle(plate: str) -> Vehicle:
    return Vehicle(plate, Size.SMALL)


def car(plate: str) -> Vehicle:
    return Vehicle(plate, Size.COMPACT)


def van(plate: str) -> Vehicle:
    return Vehicle(plate, Size.LARGE)


@dataclass
class Spot:
    level: int
    number: int
    size: Size
    vehicle: Vehicle | None = None

    def key(self) -> tuple[int, int]:
        return (self.level, self.number)


@dataclass
class Ticket:
    id: int
    vehicle: Vehicle
    spot: Spot
    entered_at: datetime
    paid: float | None = None


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, ticket: Ticket, exited_at: datetime) -> float: ...


class HourlyPricing(PricingStrategy):
    RATES = {Size.SMALL: 1.0, Size.COMPACT: 2.0, Size.LARGE: 4.0}

    def fee(self, ticket, exited_at):
        hours = max(1, math.ceil((exited_at - ticket.entered_at) / timedelta(hours=1)))
        return hours * self.RATES[ticket.vehicle.size]


class GarageFullError(Exception):
    pass


@dataclass
class Garage:
    pricing: PricingStrategy = field(default_factory=HourlyPricing)
    spots: dict[tuple[int, int], Spot] = field(default_factory=dict)
    free: dict[Size, list[tuple[int, int]]] = field(default_factory=lambda: {s: [] for s in Size})
    tickets: dict[int, Ticket] = field(default_factory=dict)
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1))
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def add_level(self, level: int, sizes: dict[Size, int]) -> None:
        n = itertools.count(1)
        for size, count in sizes.items():
            for _ in range(count):
                spot = Spot(level, next(n), size)
                self.spots[spot.key()] = spot
                heapq.heappush(self.free[size], spot.key())  # lowest level first = nearest

    def park(self, vehicle: Vehicle, now: datetime) -> Ticket:
        with self._lock:
            for size in Size:
                if size >= vehicle.size and self.free[size]:
                    spot = self.spots[heapq.heappop(self.free[size])]
                    spot.vehicle = vehicle
                    ticket = Ticket(next(self._ids), vehicle, spot, now)
                    self.tickets[ticket.id] = ticket
                    return ticket
        raise GarageFullError(f"no spot for {vehicle.size.name}")

    def leave(self, ticket_id: int, now: datetime) -> float:
        with self._lock:
            ticket = self.tickets[ticket_id]
            if ticket.paid is not None:      # idempotent exit
                return ticket.paid
            ticket.paid = self.pricing.fee(ticket, now)
            ticket.spot.vehicle = None
            heapq.heappush(self.free[ticket.spot.size], ticket.spot.key())
            return ticket.paid

    def free_count(self) -> dict[str, int]:
        return {s.name: len(self.free[s]) for s in Size}


if __name__ == "__main__":
    t0 = datetime(2026, 12, 21, 9, 0)
    g = Garage()
    g.add_level(1, {Size.SMALL: 1, Size.COMPACT: 1, Size.LARGE: 1})
    g.add_level(2, {Size.COMPACT: 1})
    bike = g.park(motorcycle("KA-01"), t0)
    assert bike.spot.size is Size.SMALL
    c1 = g.park(car("KA-02"), t0)
    assert c1.spot.key() == (1, 2)                     # nearest compact (level 1)
    c2 = g.park(car("KA-03"), t0)
    assert c2.spot.key() == (2, 1)                     # level 2 compact before a large spot
    c3 = g.park(car("KA-04"), t0)
    assert c3.spot.size is Size.LARGE                  # a car may use a large spot
    try:
        g.park(van("KA-05"), t0)
        raise AssertionError("garage should be full for vans")
    except GarageFullError:
        pass
    assert g.leave(c3.id, t0 + timedelta(minutes=150)) == 6.0   # 3 hours x 2.0
    assert g.leave(c3.id, t0 + timedelta(hours=9)) == 6.0       # second exit: same fee
    assert g.park(van("KA-05"), t0).spot.size is Size.LARGE      # freed large spot reused
    assert g.free_count() == {"SMALL": 0, "COMPACT": 0, "LARGE": 0}
    print("l06 ok")
