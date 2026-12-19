"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional


class NumMatrix:
    def __init__(self, matrix: List[List[int]]) -> None:
        raise NotImplementedError("neet: replace me")

    def sumRegion(self, row1: int, col1: int, row2: int, col2: int) -> int:
        raise NotImplementedError("neet: replace me")
