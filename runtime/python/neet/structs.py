"""LeetCode's ListNode and TreeNode, plus converters used by the grader."""
from __future__ import annotations

from collections import deque
from typing import Optional

MAX_NODES = 2_000_000


class ListNode:
    def __init__(self, val: int = 0, next: Optional["ListNode"] = None):
        self.val = val
        self.next = next

    def __repr__(self) -> str:
        return f"ListNode({list_to_values(self)})"


class TreeNode:
    def __init__(self, val: int = 0, left: Optional["TreeNode"] = None, right: Optional["TreeNode"] = None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self) -> str:
        return f"TreeNode({tree_to_values(self)})"


def values_to_list(vals: list[int]) -> Optional[ListNode]:
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def list_to_values(head: Optional[ListNode]) -> list[int]:
    out = []
    while head is not None:
        out.append(head.val)
        if len(out) > MAX_NODES:
            raise RuntimeError("linked list too long: is there a cycle?")
        head = head.next
    return out


def values_to_tree(vals: list[Optional[int]]) -> Optional[TreeNode]:
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while i < len(vals):
        node = q.popleft()
        if vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals):
            if vals[i] is not None:
                node.right = TreeNode(vals[i])
                q.append(node.right)
            i += 1
    return root


def tree_to_values(root: Optional[TreeNode]) -> list[Optional[int]]:
    out: list[Optional[int]] = []
    q = deque([root])
    while q:
        n = q.popleft()
        if n is None:
            out.append(None)
            continue
        out.append(n.val)
        if len(out) > MAX_NODES:
            raise RuntimeError("tree too big: is there a cycle?")
        q.append(n.left)
        q.append(n.right)
    while out and out[-1] is None:
        out.pop()
    return out
