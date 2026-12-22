def gen(rng, sz):
    n = rng.randint(0, 7) if sz == "small" else 200_000
    vals = [rng.randint(-3, 3) if sz == "small" else rng.randint(-10**5, 10**5) for _ in range(n)]
    pos = rng.randint(-1, n - 1) if n and rng.random() < 0.6 else -1
    if sz != "small" and n:
        pos = rng.choice([-1, 0, n - 1, rng.randrange(n)])
    return {"head": [vals, pos]}
