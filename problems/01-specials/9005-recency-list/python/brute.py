"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class RecencyList:
    def __init__(self) -> None:
        raise NotImplementedError("neet: replace me")

    def touch(self, key: int) -> None:
        raise NotImplementedError("neet: replace me")

    def remove(self, key: int) -> bool:
        raise NotImplementedError("neet: replace me")

    def popOldest(self) -> int:
        raise NotImplementedError("neet: replace me")

    def size(self) -> int:
        raise NotImplementedError("neet: replace me")
