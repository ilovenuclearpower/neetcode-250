def gen(rng, sz):
    n = rng.randint(0, 6) if sz == "small" else 100_000
    out = []
    for _ in range(n):
        v = rng.randint(-3, 3) if sz == "small" else rng.randint(-10**4, 10**4)
        out.append([v, rng.randrange(n) if rng.random() < 0.7 else None])
    return {"head": out}
