from harness.genlib import ints


def gen(rng, sz):
    n = rng.randint(1, 9) if sz == "small" else 200_000 + rng.randint(0, 1)
    return {"head": ints(rng, n, 1, 1000)}
