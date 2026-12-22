"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class MyCircularQueue:
    def __init__(self, k: int) -> None:
        raise NotImplementedError("neet: replace me")

    def enQueue(self, value: int) -> bool:
        raise NotImplementedError("neet: replace me")

    def deQueue(self) -> bool:
        raise NotImplementedError("neet: replace me")

    def Front(self) -> int:
        raise NotImplementedError("neet: replace me")

    def Rear(self) -> int:
        raise NotImplementedError("neet: replace me")

    def isEmpty(self) -> bool:
        raise NotImplementedError("neet: replace me")

    def isFull(self) -> bool:
        raise NotImplementedError("neet: replace me")
