def gen(rng, sz):
    n = rng.randint(1, 9) if sz == "small" else 200_000
    hi = 9 if sz == "small" else 10**4
    return {"prices": [rng.randint(0, hi) for _ in range(n)]}
