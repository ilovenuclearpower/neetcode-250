"""Optimal solution. Write notes.md before you translate it."""

from typing import List, Optional


class ListNode:
    def __init__(self, val: int, next, prev):
        self.val = val
        self.next = next
        self.prev = prev


class LinkedList:
    def __init__(self):
        self.head = ListNode(-1, None, None)
        self.tail = ListNode(-1, None, None)
        self.head.next = self.tail
        self.tail.prev = self.head
        self.size = 0

    def append(self, val):
        inserted = ListNode(val, self.tail, self.tail.prev)
        self.tail.prev.next = inserted
        self.tail.prev = inserted
        self.size += 1

    def pop(self):
        if self.tail.prev == self.head:
            return None
        out = self.tail.prev
        self.tail.prev.prev.next = self.tail
        self.tail.prev = out.prev
        self.size -= 1
        return out

    def pop_left(self):
        if self.head.next == self.tail:
            return None
        out = self.head.next
        self.head.next = out.next
        self.head.next.prev = self.head
        self.size -= 1
        return out

    def move_to_front(self, val: int):
        target = self.search(val)
        if target:
            target.prev.next = target.next
            target.next.prev = target.prev
            self.append(target.val)
            self.size -= 1

    def search(self, val: int):
        curr = self.head
        while curr and curr.val != val:
            curr = curr.next
        if curr and curr.val == val:
            return curr
        return None


class RecencyList:
    def __init__(self) -> None:
        self.internal = LinkedList()
        self.map = {}

    def touch(self, key: int) -> None:
        if key not in self.map:
            self.internal.append(key)
            self.map[key] = self.internal.tail.prev
            return None
        target = self.map[key]
        target.prev.next = target.next
        target.next.prev = target.prev
        self.internal.size -= 1
        self.internal.append(key)
        self.map[key] = self.internal.tail.prev

    def remove(self, key: int) -> bool:
        if key in self.map:
            target = self.map[key]
            target.next.prev = target.prev
            target.prev.next = target.next
            del self.map[key]
            self.internal.size -= 1
            return True
        return False

    def popOldest(self) -> int:
        out = self.internal.pop_left()
        if out:
            return out.val
        return -1

    def size(self) -> int:
        return self.internal.size
