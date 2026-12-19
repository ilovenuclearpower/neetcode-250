from harness.genlib import ints, size


def gen(rng, sz):
    n = size(rng, sz, (0, 9), 500_000)
    hi = 4 if sz == "small" else 50
    return {"nums": ints(rng, n, 0, hi), "val": rng.randint(0, hi + 1)}
