"""Small helpers for the random input generators (gen.py in each problem).

Generators take (rng, size): "small" inputs are tiny so your brute force can
check them and a failure is easy to read; "large" inputs are big enough that
only the intended time complexity finishes in time. Large inputs are often
bigger than LeetCode's own limits, on purpose, so that a slow algorithm
can't hide behind a fast language.
"""
from __future__ import annotations

import random
import string

LOWER = string.ascii_lowercase


def size(rng: random.Random, size: str, small: tuple[int, int], large: int) -> int:
    """A length: random in `small` for small inputs, exactly `large` for large ones."""
    return rng.randint(*small) if size == "small" else large


def ints(rng: random.Random, n: int, lo: int, hi: int) -> list[int]:
    return [rng.randint(lo, hi) for _ in range(n)]


def word(rng: random.Random, n: int, alphabet: str = LOWER) -> str:
    return "".join(rng.choice(alphabet) for _ in range(n))


def pick_range(rng: random.Random, size: str, small_span: int, lo: int, hi: int) -> tuple[int, int]:
    """Small inputs draw from a narrow value range so duplicates and collisions actually happen."""
    if size == "small":
        return -small_span if lo < 0 else 0, small_span
    return lo, hi
