from harness.genlib import size, word


def gen(rng, sz):
    n = size(rng, sz, (1, 8), 300_000)
    alphabet = "abc" if sz == "small" else "abcdefghijklmnopqrstuvwxyz"
    s = word(rng, n, alphabet)
    roll = rng.random()
    if roll < 0.5:  # a true anagram
        chars = list(s)
        rng.shuffle(chars)
        t = "".join(chars)
    elif roll < 0.8:  # one letter changed
        chars = list(s)
        rng.shuffle(chars)
        i = rng.randrange(n)
        chars[i] = rng.choice([c for c in alphabet if c != chars[i]])
        t = "".join(chars)
    else:
        t = word(rng, size(rng, sz, (1, 8), n), alphabet)
    return {"s": s, "t": t}
