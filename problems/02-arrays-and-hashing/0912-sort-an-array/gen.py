from harness.genlib import ints, size


def gen(rng, sz):
    n = size(rng, sz, (1, 10), 100_000)
    if sz == "small":
        return {"nums": ints(rng, n, -9, 9)}
    # One third random, one third only 0..2 (many equal values),
    # one third already sorted: the inputs that break naive quicksorts.
    k = n // 3
    sorted_part = sorted(ints(rng, n - 2 * k, -50_000, 50_000))
    return {"nums": ints(rng, k, -50_000, 50_000) + ints(rng, k, 0, 2) + sorted_part}
