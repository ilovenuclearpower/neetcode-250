from harness.genlib import ints, size


def gen(rng, sz):
    return {"nums": ints(rng, size(rng, sz, (1, 10), 500_000), 0, 2)}
