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


# ------------------------------------------------- 141 and 138 input shapes

def values_to_cycle_list(vals: list[int], pos: int) -> Optional[ListNode]:
    """A list whose tail links back to node `pos` (-1: no cycle), like LeetCode 141."""
    nodes = [ListNode(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


class Node:
    """LeetCode 138's node: a linked list where each node also has a `random` pointer."""

    def __init__(self, x: int, next: Optional["Node"] = None, random: Optional["Node"] = None):
        self.val = int(x)
        self.next = next
        self.random = random

    def __repr__(self) -> str:
        return f"Node({self.val})"


POISON = -(10**9) - 7  # written into input nodes after your call; see random_list_to_values


def values_to_random_list(pairs: list) -> tuple[Optional[Node], list[Node]]:
    nodes = [Node(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        nodes[i].random = None if r is None else nodes[r]
    return (nodes[0] if nodes else None), nodes


def random_list_to_values(head: Optional[Node], inputs: list[Node] = ()) -> list:
    """Serialize as [[val, random_index], ...]. Input nodes are poisoned first, so
    a "copy" that reuses any original node shows up as a wrong value."""
    for n in inputs:
        n.val = POISON
    order, index = [], {}
    while head is not None:
        if id(head) in index:
            raise RuntimeError("your copied list has a cycle through next")
        index[id(head)] = len(order)
        order.append(head)
        if len(order) > MAX_NODES:
            raise RuntimeError("linked list too long: is there a cycle?")
        head = head.next
    out = []
    for n in order:
        r = n.random
        if r is not None and id(r) not in index:
            raise RuntimeError("a random pointer points outside your copied list (at the original list?)")
        out.append([n.val, None if r is None else index[id(r)]])
    return out
