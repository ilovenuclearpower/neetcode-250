from harness.genlib import ints


def gen(rng, sz):
    L = rng.randint(1, 8) if sz == "small" else 200_000
    n = rng.randint(1, L) if sz == "small" else rng.choice([1, L, rng.randint(1, L)])
    return {"head": ints(rng, L, 0, 100), "n": n}
