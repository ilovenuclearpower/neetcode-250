"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class ExpiringMap:
    def __init__(self, ttl: int) -> None:
        raise NotImplementedError("neet: replace me")

    def put(self, key: int, value: int, now: int) -> None:
        raise NotImplementedError("neet: replace me")

    def get(self, key: int, now: int) -> int:
        raise NotImplementedError("neet: replace me")

    def count(self, now: int) -> int:
        raise NotImplementedError("neet: replace me")
