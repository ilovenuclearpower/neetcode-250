"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class TTLCache:
    def __init__(self, capacity: int, ttl: int) -> None:
        raise NotImplementedError("neet: replace me")

    def get(self, key: int, now: int) -> int:
        raise NotImplementedError("neet: replace me")

    def put(self, key: int, value: int, now: int) -> None:
        raise NotImplementedError("neet: replace me")
