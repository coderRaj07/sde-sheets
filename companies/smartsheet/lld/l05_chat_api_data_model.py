"""
L5. Design an API and data model for real-time chat  —  API design, data model, OOP
Source: Smartsheet Senior Software Engineer, February 2026 (LLD of HLD H1).

Question
    Define the entities, REST + WebSocket API and the core classes of a chat service
    (rooms for a live event, plus direct messages): send, receive in order, edit,
    delete, read receipts, history pagination.

Data model (SQL-ish; production store for messages = Cassandra/DynamoDB)
    users(id, name)
    rooms(id, kind['event'|'dm'|'group'], title, created_at)
    room_members(room_id, user_id, role, joined_at, last_read_seq)   PK(room_id, user_id)
    messages(room_id, seq, id, sender_id, body, client_msg_id, created_at, edited_at,
             deleted)   PK(room_id, seq)  UNIQUE(room_id, sender_id, client_msg_id)

REST
    POST   /rooms                         {kind, title, members}       -> room
    GET    /rooms/{id}/messages?before_seq=&limit=50                   -> page, next cursor
    PATCH  /rooms/{id}/messages/{msg_id}  {body}                        (sender only)
    DELETE /rooms/{id}/messages/{msg_id}                                (sender/moderator)
    POST   /rooms/{id}/read               {seq}                         read receipt
WebSocket  wss://chat/ws?token=...
    client -> {"op":"subscribe","room":id,"since_seq":n}
    client -> {"op":"send","room":id,"client_msg_id":uuid,"body":"..."}
    server -> {"op":"msg","room":id,"seq":n,"id":...,"sender":...,"body":...}
    server -> {"op":"ack","client_msg_id":uuid,"seq":n}   (idempotent: resend = same ack)
    server -> {"op":"edit"|"delete"|"read", ...}

Classes below: Room assigns per-room seq (ordering), dedupes by client_msg_id
(idempotent retries), keeps history pages by seq cursor, and pushes to subscribed
connections (Observer). Cursor pagination by seq never skips or repeats messages
while new ones arrive, unlike OFFSET.
"""
from __future__ import annotations

import itertools
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable


@dataclass
class Message:
    id: str
    room_id: str
    seq: int
    sender_id: str
    body: str
    client_msg_id: str
    created_at: datetime = field(default_factory=datetime.now)
    edited_at: datetime | None = None
    deleted: bool = False


class Room:
    def __init__(self, room_id: str, members: set[str]):
        self.id, self.members = room_id, set(members)
        self.messages: list[Message] = []  # ordered by seq
        self._seq = itertools.count(1)
        self._by_client_id: dict[tuple[str, str], Message] = {}
        self.listeners: dict[str, Callable[[dict], None]] = {}
        self.last_read: dict[str, int] = {}

    def _broadcast(self, event: dict) -> None:
        for push in list(self.listeners.values()):
            push(event)

    def subscribe(self, conn_id: str, push: Callable[[dict], None], since_seq: int = 0) -> None:
        for m in self.messages:  # replay what the client missed while disconnected
            if m.seq > since_seq:
                push(self._event(m))
        self.listeners[conn_id] = push

    def send(self, sender: str, body: str, client_msg_id: str) -> Message:
        if sender not in self.members:
            raise PermissionError("not a member")
        if not body.strip() or len(body) > 4000:
            raise ValueError("empty or too long")
        key = (sender, client_msg_id)
        if key in self._by_client_id:  # retry of a message we already stored
            return self._by_client_id[key]
        m = Message(str(uuid.uuid4()), self.id, next(self._seq), sender, body, client_msg_id)
        self.messages.append(m)
        self._by_client_id[key] = m
        self._broadcast(self._event(m))
        return m

    def edit(self, user: str, msg_id: str, body: str) -> None:
        m = self._find(msg_id)
        if m.sender_id != user or m.deleted:
            raise PermissionError("cannot edit")
        m.body, m.edited_at = body, datetime.now()
        self._broadcast({"op": "edit", "id": m.id, "body": body})

    def delete(self, user: str, msg_id: str) -> None:
        m = self._find(msg_id)
        if m.sender_id != user:
            raise PermissionError("cannot delete")
        m.deleted, m.body = True, ""
        self._broadcast({"op": "delete", "id": m.id})

    def history(self, before_seq: int | None = None, limit: int = 50) -> tuple[list[Message], int | None]:
        older = [m for m in self.messages if before_seq is None or m.seq < before_seq]
        page = older[-limit:]
        next_cursor = page[0].seq if len(older) > limit else None
        return page, next_cursor

    def mark_read(self, user: str, seq: int) -> None:
        self.last_read[user] = max(seq, self.last_read.get(user, 0))
        self._broadcast({"op": "read", "user": user, "seq": self.last_read[user]})

    def unread_count(self, user: str) -> int:
        return sum(1 for m in self.messages if m.seq > self.last_read.get(user, 0) and m.sender_id != user)

    def _find(self, msg_id: str) -> Message:
        return next(m for m in self.messages if m.id == msg_id)

    @staticmethod
    def _event(m: Message) -> dict:
        return {"op": "msg", "room": m.room_id, "seq": m.seq, "id": m.id, "sender": m.sender_id, "body": m.body}


if __name__ == "__main__":
    room = Room("event-42", {"ann", "bo", "cy"})
    got_bo: list[dict] = []
    room.subscribe("conn-bo", got_bo.append)
    m1 = room.send("ann", "kick-off!", "c-1")
    assert room.send("ann", "kick-off!", "c-1") is m1          # retry -> same message
    for i in range(2, 8):
        room.send("cy", f"msg {i}", f"c-{i}")
    assert [e["seq"] for e in got_bo] == list(range(1, 8))      # in order, no duplicates
    late: list[dict] = []
    room.subscribe("conn-late", late.append, since_seq=5)       # reconnect with last seen
    assert [e["seq"] for e in late] == [6, 7]
    page, cursor = room.history(limit=3)
    assert [m.seq for m in page] == [5, 6, 7] and cursor == 5
    page2, cursor2 = room.history(before_seq=cursor, limit=3)
    assert [m.seq for m in page2] == [2, 3, 4] and cursor2 == 2
    room.edit("ann", m1.id, "kick-off!!")
    room.mark_read("bo", 4)
    assert room.unread_count("bo") == 3
    try:
        room.delete("bo", m1.id)
        raise AssertionError("bo deleted ann's message")
    except PermissionError:
        pass
    print("l05 ok")
