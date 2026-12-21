"""
Q10. Merge Sorted Lists  —  Linked List  (LeetCode 21, follow-up LeetCode 23)
Reported: Smartsheet interview-question collections.

Question
    Merge two sorted singly linked lists into one sorted list by splicing nodes.
    1->2->4 + 1->3->4 -> 1->1->2->3->4->4
    Follow-up: merge k sorted lists.

Approach
    Dummy head + tail pointer; repeatedly attach the smaller head. Attach whatever
    remains at the end. For k lists use a min-heap of (value, index, node): pop the
    smallest, push its next. The index breaks ties so nodes are never compared.

Complexity: two lists O(n + m) time, O(1) space.
            k lists O(N log k) time, O(k) heap (N = total nodes).
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass
from typing import Optional


@dataclass
class ListNode:
    val: int
    next: Optional["ListNode"] = None


def merge_two(a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
    dummy = tail = ListNode(0)
    while a and b:
        if a.val <= b.val:  # <= keeps the merge stable
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def merge_k(lists: list[Optional[ListNode]]) -> Optional[ListNode]:
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(heap)
    dummy = tail = ListNode(0)
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next = tail = node
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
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
    assert to_list(merge_two(build([1, 2, 4]), build([1, 3, 4]))) == [1, 1, 2, 3, 4, 4]
    assert to_list(merge_two(build([]), build([0]))) == [0]
    assert to_list(merge_k([build([1, 4, 5]), build([1, 3, 4]), build([2, 6])])) == [1, 1, 2, 3, 4, 4, 5, 6]
    assert to_list(merge_k([])) == []
    print("q10 ok")
