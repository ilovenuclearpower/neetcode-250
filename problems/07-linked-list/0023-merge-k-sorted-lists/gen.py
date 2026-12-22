def gen(rng, sz):
    if sz == "small":
        k = rng.randint(0, 5)
        return {"lists": [sorted(rng.randint(-6, 6) for _ in range(rng.randint(0, 4))) for _ in range(k)]}
    k, total = 5_000, 200_000
    lists = [[] for _ in range(k)]
    for _ in range(total):
        lists[rng.randrange(k)].append(rng.randint(-10**4, 10**4))
    return {"lists": [sorted(l) for l in lists]}
