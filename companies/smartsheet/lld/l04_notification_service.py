"""
L4. Design an extensible notification service  —  OOP, Strategy, Observer, priority queue
Source: preparation extension (not separately verified as a Smartsheet question).

Question
    Support multiple clients (apps that send notifications), multiple subscribers per
    client, HIGH / MEDIUM / LOW priorities, per-subscriber preferences (channels, quiet
    hours, minimum priority), and new channels (email, SMS, push, Slack...) without
    changing the core.

Design
    * Priority (Enum, ordered).
    * Notification: client_id, topic, priority, title, body, idempotency key.
    * Channel (Strategy interface): send(subscriber, notification). EmailChannel,
      SmsChannel, PushChannel... registered in a ChannelRegistry -> open/closed.
    * Preference: channels, min_priority, quiet_hours; HIGH bypasses quiet hours.
    * Subscriber: id, contact per channel, preferences per topic (default fallback).
    * Client: registers topics; subscribers subscribe to (client, topic) — Observer.
    * NotificationService: publish() -> dedupe by key -> fan out to subscribers ->
      enqueue (priority, seq, delivery) in a heap -> dispatch() drains HIGH first.
      Failed sends retry with backoff up to max_attempts, then go to a dead-letter list.
    In production the heap is per-priority queues (Kafka topics / SQS queues) with more
    workers on the HIGH queue, and channels are separate worker pools.
"""
from __future__ import annotations

import heapq
import itertools
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import IntEnum


class Priority(IntEnum):
    HIGH = 0  # smaller = dispatched first
    MEDIUM = 1
    LOW = 2


@dataclass(frozen=True)
class Notification:
    client_id: str
    topic: str
    priority: Priority
    title: str
    body: str
    key: str  # idempotency key from the client


@dataclass
class Preference:
    channels: tuple[str, ...] = ("email",)
    min_priority: Priority = Priority.LOW  # receive this priority and more urgent
    quiet_hours: tuple[int, int] | None = None  # (start_hour, end_hour)

    def allows(self, n: Notification, hour: int) -> bool:
        if n.priority > self.min_priority:
            return False
        if self.quiet_hours and n.priority is not Priority.HIGH:
            start, end = self.quiet_hours
            quiet = start <= hour < end if start < end else hour >= start or hour < end
            if quiet:
                return False
        return True


@dataclass
class Subscriber:
    id: str
    contacts: dict[str, str]
    preferences: dict[str, Preference] = field(default_factory=dict)  # topic -> pref
    default: Preference = field(default_factory=Preference)

    def pref_for(self, topic: str) -> Preference:
        return self.preferences.get(topic, self.default)


class Channel(ABC):
    name: str

    @abstractmethod
    def send(self, to: str, n: Notification) -> None: ...


class RecordingChannel(Channel):
    def __init__(self, name: str, fail_times: int = 0):
        self.name, self.sent, self._fail = name, [], fail_times

    def send(self, to, n):
        if self._fail:
            self._fail -= 1
            raise ConnectionError(f"{self.name} provider down")
        self.sent.append((to, n.title))


class ChannelRegistry:
    def __init__(self):
        self._channels: dict[str, Channel] = {}

    def register(self, ch: Channel) -> None:
        self._channels[ch.name] = ch

    def get(self, name: str) -> Channel | None:
        return self._channels.get(name)


@dataclass(order=True)
class Delivery:
    priority: Priority
    seq: int
    subscriber: Subscriber = field(compare=False)
    channel: str = field(compare=False)
    notification: Notification = field(compare=False)
    attempts: int = field(default=0, compare=False)


class NotificationService:
    def __init__(self, registry: ChannelRegistry, max_attempts: int = 3):
        self.registry, self.max_attempts = registry, max_attempts
        self.subscriptions: dict[tuple[str, str], list[Subscriber]] = {}
        self.queue: list[Delivery] = []
        self.seen_keys: set[tuple[str, str]] = set()
        self.dead_letters: list[Delivery] = []
        self._seq = itertools.count()

    def subscribe(self, client_id: str, topic: str, sub: Subscriber) -> None:
        self.subscriptions.setdefault((client_id, topic), []).append(sub)

    def publish(self, n: Notification, hour: int) -> int:
        if (n.client_id, n.key) in self.seen_keys:
            return 0  # duplicate publish from a retrying client
        self.seen_keys.add((n.client_id, n.key))
        queued = 0
        for sub in self.subscriptions.get((n.client_id, n.topic), []):
            pref = sub.pref_for(n.topic)
            if not pref.allows(n, hour):
                continue
            for ch in pref.channels:
                if ch in sub.contacts and self.registry.get(ch):
                    heapq.heappush(self.queue, Delivery(n.priority, next(self._seq), sub, ch, n))
                    queued += 1
        return queued

    def dispatch(self) -> list[tuple[str, str, str]]:
        log = []
        while self.queue:
            d = heapq.heappop(self.queue)
            try:
                self.registry.get(d.channel).send(d.subscriber.contacts[d.channel], d.notification)
                log.append((d.notification.priority.name, d.channel, d.subscriber.id))
            except ConnectionError:
                d.attempts += 1
                if d.attempts < self.max_attempts:
                    # real system: re-enqueue with a delay of base * 2**attempts + jitter
                    d.seq = next(self._seq)
                    heapq.heappush(self.queue, d)
                else:
                    self.dead_letters.append(d)
        return log


if __name__ == "__main__":
    email, sms, slack = RecordingChannel("email"), RecordingChannel("sms", fail_times=1), RecordingChannel("slack", fail_times=10**6)
    reg = ChannelRegistry()
    for ch in (email, sms, slack):
        reg.register(ch)  # adding a channel = one class + one register call
    svc = NotificationService(reg)

    alice = Subscriber("alice", {"email": "a@x.com", "sms": "+91..."},
                       {"billing": Preference(("email", "sms"), Priority.MEDIUM, quiet_hours=(22, 7))})
    bob = Subscriber("bob", {"email": "b@x.com", "slack": "@bob"}, default=Preference(("email", "slack")))
    for s in (alice, bob):
        svc.subscribe("smartsheet", "billing", s)

    low = Notification("smartsheet", "billing", Priority.LOW, "Tip", "...", "k1")
    high = Notification("smartsheet", "billing", Priority.HIGH, "Payment failed", "...", "k2")
    med = Notification("smartsheet", "billing", Priority.MEDIUM, "Invoice", "...", "k3")
    assert svc.publish(low, hour=12) == 2          # alice filters LOW; bob email+slack
    assert svc.publish(high, hour=23) == 4         # HIGH ignores alice's quiet hours
    assert svc.publish(med, hour=23) == 2          # alice in quiet hours -> only bob
    assert svc.publish(high, hour=23) == 0         # duplicate key ignored
    log = svc.dispatch()
    assert log[0][0] == "HIGH"                     # HIGH drained first
    assert len(sms.sent) == 1                      # retried after one failure
    assert len(svc.dead_letters) == 3              # slack always failing -> DLQ
    print("l04 ok")
