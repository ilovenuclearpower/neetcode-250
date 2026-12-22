from harness.genlib import ints, size


def gen(rng, sz):
    n = size(rng, sz, (0, 8), 200_000)
    return {"head": ints(rng, n, -5000, 5000) if sz != "small" else ints(rng, n, -9, 9)}
