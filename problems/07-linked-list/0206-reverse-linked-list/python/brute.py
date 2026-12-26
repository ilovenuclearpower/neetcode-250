"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional
from neet import ListNode


class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        curr = head
        prev = None
        while curr:
            print(curr, prev)
            next = curr.next
            curr.next = prev
            prev = curr
            curr = next
        return prev
