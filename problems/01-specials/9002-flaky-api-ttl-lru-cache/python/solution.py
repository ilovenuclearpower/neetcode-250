"""Optimal solution. Write notes.md before you translate it."""

from typing import List, Optional
from collections import deque


class CacheEntry:
    def __init__(self, value: int, tick: int):
        self.value = value
        self.tick = tick

    def __repr__(self):
        return f"[{self.value}, {self.tick}]"


class TTLCache:
    def __init__(self, capacity: int, ttl: int) -> None:
        raise NotImplementedError("neet replace me")

    def get(self, key: int, now: int) -> int:
        raise NotImplementedError("neet replace me")

    def put(self, key: int, value: int, now: int) -> None:
        raise NotImplementedError("neet replace me")

    def stale_check(self, key, tick):
        raise NotImplementedError("neet replace me")
