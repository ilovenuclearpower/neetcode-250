from harness.genlib import ints


def gen(rng, sz):
    if sz == "small":
        a, b = rng.randint(0, 6), rng.randint(0, 6)
        return {"list1": sorted(ints(rng, a, -5, 5)), "list2": sorted(ints(rng, b, -5, 5))}
    n = 100_000
    return {"list1": sorted(ints(rng, n, -10**6, 10**6)), "list2": sorted(ints(rng, n, -10**6, 10**6))}
