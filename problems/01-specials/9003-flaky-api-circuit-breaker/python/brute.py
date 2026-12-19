"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class CircuitBreaker:
    def __init__(self, failureThreshold: int, cooldown: int) -> None:
        raise NotImplementedError("neet: replace me")

    def allowRequest(self, now: int) -> bool:
        raise NotImplementedError("neet: replace me")

    def recordResult(self, success: bool, now: int) -> None:
        raise NotImplementedError("neet: replace me")

    def state(self) -> str:
        raise NotImplementedError("neet: replace me")
