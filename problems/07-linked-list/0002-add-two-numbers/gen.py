def _num(rng, n):
    d = [rng.randint(0, 9) for _ in range(n)]
    if n > 1:
        d[-1] = rng.randint(1, 9)  # most significant digit is last
    return d


def gen(rng, sz):
    if sz == "small":
        return {"l1": _num(rng, rng.randint(1, 6)), "l2": _num(rng, rng.randint(1, 6))}
    a = 200_000
    if rng.random() < 0.5:  # all nines: the carry ripples the whole way
        return {"l1": [9] * a, "l2": [1]}
    return {"l1": _num(rng, a), "l2": _num(rng, rng.randint(1, a))}
