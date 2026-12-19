from harness.genlib import size, word


def gen(rng, sz):
    n = size(rng, sz, (1, 5), 2_000)
    alphabet = "ab" if sz == "small" else "abcdefghijklmnopqrstuvwxyz"
    common = word(rng, rng.randint(0, 4) if sz == "small" else 1_500, alphabet)
    strs = [common + word(rng, rng.randint(0, 3) if sz == "small" else rng.randint(0, 500), alphabet)
            for _ in range(n)]
    return {"strs": strs}
