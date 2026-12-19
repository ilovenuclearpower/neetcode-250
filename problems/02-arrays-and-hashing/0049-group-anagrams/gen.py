from harness.genlib import size, word


def gen(rng, sz):
    n = size(rng, sz, (1, 8), 100_000)
    if sz == "small":
        return {"strs": [word(rng, rng.randint(0, 3), "abc") for _ in range(n)]}
    bases = [word(rng, rng.randint(1, 20)) for _ in range(5_000)]
    strs = []
    for _ in range(n):
        chars = list(rng.choice(bases))
        rng.shuffle(chars)
        strs.append("".join(chars))
    return {"strs": strs}
