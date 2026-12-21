"""
Q10. Merge Sorted Lists  —  Two pointers, Arrays (linked-list variant: LeetCode 21 / 23)
Reported: Interview Query question bank (listed for Smartsheet): "Given two sorted lists, write a
function to merge them into one sorted list."

Question
    Merge two sorted Python lists into one sorted list without calling sorted().
    [1, 2, 5] + [2, 4, 6] -> [1, 2, 2, 4, 5, 6]
    Follow-ups: merge k sorted lists; the same thing on singly linked lists (LeetCode 21 / 23).

Approach
    Two pointers, one per list; append the smaller head and advance it. When one list runs out,
    append the rest of the other. Using <= keeps the merge stable.
    k lists: a min-heap of (value, list index, position) — pop the smallest, push the next item
    from the same list. Linked lists: the same idea with a dummy head node.

Complexity: two lists O(n + m) time and O(n + m) output; k lists O(N log k) time, O(k) heap.
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass
from typing import Optional


def merge_lists(a: list[int], b: list[int]) -> list[int]:
    i = j = 0
    out: list[int] = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def merge_k_lists(lists: list[list[int]]) -> list[int]:
    heap = [(lst[0], k, 0) for k, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        value, k, pos = heapq.heappop(heap)
        out.append(value)
        if pos + 1 < len(lists[k]):
            heapq.heappush(heap, (lists[k][pos + 1], k, pos + 1))
    return out


@dataclass
class ListNode:
    val: int
    next: Optional["ListNode"] = None


def merge_linked(a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
    dummy = tail = ListNode(0)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def build(values: list[int]) -> Optional[ListNode]:
    dummy = tail = ListNode(0)
    for v in values:
        tail.next = tail = ListNode(v)
    return dummy.next


def to_list(node: Optional[ListNode]) -> list[int]:
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out


if __name__ == "__main__":
    assert merge_lists([1, 2, 5], [2, 4, 6]) == [1, 2, 2, 4, 5, 6]
    assert merge_lists([], [1]) == [1] and merge_lists([], []) == []
    assert merge_k_lists([[1, 4, 5], [1, 3, 4], [2, 6], []]) == [1, 1, 2, 3, 4, 4, 5, 6]
    assert to_list(merge_linked(build([1, 2, 4]), build([1, 3, 4]))) == [1, 1, 2, 3, 4, 4]
    import random
    for _ in range(200):
        x = sorted(random.choices(range(50), k=random.randint(0, 8)))
        y = sorted(random.choices(range(50), k=random.randint(0, 8)))
        assert merge_lists(x, y) == sorted(x + y)
    print("q10 ok")
