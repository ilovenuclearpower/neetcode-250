from harness.genlib import ints, size


def gen(rng, sz):
    return {"nums": ints(rng, size(rng, sz, (1, 8), 500_000), 1, 1000)}
