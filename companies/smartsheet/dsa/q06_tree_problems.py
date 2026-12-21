"""
Q6. Tree problems  —  Trees, DFS/BFS
Reported: tree questions are mentioned but no exact problem has been published anywhere public.
What candidates did report (searched LeetCode Discuss, Glassdoor, UIRound, AmbitionBox, Blind):
  * Senior Software Engineer, India (Glassdoor): rounds covered "Trees, Db design and HLD".
  * Software Engineer technical screen (Glassdoor): "time complexity of hash table and binary tree
    operations" (answered in CS fundamentals C25).
  * Smartsheet's most frequent tree problem on LeetCode's company tags (InterviewSolver):
    LeetCode 199 Binary Tree Right Side View (6e below). This is a tag, not a candidate report.
So this file covers 199 plus the tree problems that most often fill that slot:

  6a. Level-order traversal (BFS)                 LeetCode 102
  6b. Maximum depth (DFS)                          LeetCode 104
  6c. Validate a binary search tree                LeetCode 98
  6d. Lowest common ancestor of a binary tree      LeetCode 236
  6e. Right side view                              LeetCode 199
  6f. Diameter of a binary tree                    LeetCode 543

Pattern to say out loud: "BFS with a queue when the question is about levels;
DFS returning a value from children when the answer is built bottom-up."
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional


@dataclass
class Node:
    val: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def level_order(root: Optional[Node]) -> list[list[int]]:
    if not root:
        return []
    out, queue = [], deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):  # exactly one level per outer loop
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        out.append(level)
    return out


def max_depth(root: Optional[Node]) -> int:
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))


def is_valid_bst(root: Optional[Node], lo: float = float("-inf"), hi: float = float("inf")) -> bool:
    if not root:
        return True
    if not lo < root.val < hi:
        return False
    return is_valid_bst(root.left, lo, root.val) and is_valid_bst(root.right, root.val, hi)


def lowest_common_ancestor(root: Optional[Node], p: Node, q: Node) -> Optional[Node]:
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:
        return root  # p and q are in different subtrees
    return left or right


def right_side_view(root: Optional[Node]) -> list[int]:
    return [level[-1] for level in level_order(root)]


def diameter(root: Optional[Node]) -> int:
    best = 0

    def height(node: Optional[Node]) -> int:
        nonlocal best
        if not node:
            return 0
        lh, rh = height(node.left), height(node.right)
        best = max(best, lh + rh)  # longest path through this node, in edges
        return 1 + max(lh, rh)

    height(root)
    return best


if __name__ == "__main__":
    #        3
    #      /   \
    #     9     20
    #          /  \
    #         15   7
    n15, n7 = Node(15), Node(7)
    n9, n20 = Node(9), Node(20, n15, n7)
    root = Node(3, n9, n20)
    assert level_order(root) == [[3], [9, 20], [15, 7]]
    assert max_depth(root) == 3
    assert right_side_view(root) == [3, 20, 7]
    assert diameter(root) == 3
    assert lowest_common_ancestor(root, n15, n7) is n20
    assert lowest_common_ancestor(root, n9, n7) is root
    assert is_valid_bst(Node(2, Node(1), Node(3)))
    assert not is_valid_bst(Node(5, Node(1), Node(4, Node(3), Node(6))))
    print("q06 ok")
