from harness.genlib import ints


def gen(rng, sz):
    n = rng.randint(1, 9) if sz == "small" else 200_000
    k = rng.randint(1, n) if sz == "small" else rng.choice([2, 3, 1000, n, n - 1])
    return {"head": ints(rng, n, 0, 1000) if sz != "small" else ints(rng, n, 0, 9), "k": k}
