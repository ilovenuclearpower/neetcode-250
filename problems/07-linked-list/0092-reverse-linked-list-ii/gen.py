from harness.genlib import ints


def gen(rng, sz):
    n = rng.randint(1, 8) if sz == "small" else 200_000
    a, b = sorted(rng.randint(1, n) for _ in range(2))
    if sz != "small" and rng.random() < 0.5:
        a, b = 1, n
    return {"head": ints(rng, n, -500, 500) if sz != "small" else ints(rng, n, -9, 9), "left": a, "right": b}
