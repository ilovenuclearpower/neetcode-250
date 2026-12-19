"""Optimal solution. Write notes.md before you translate it."""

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
