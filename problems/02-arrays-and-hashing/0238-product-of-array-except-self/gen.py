def gen(rng, sz):
    n = rng.randint(2, 7) if sz == "small" else 200_000
    if sz == "small":
        return {"nums": [rng.choice([-3, -2, -1, 0, 1, 2, 3]) for _ in range(n)]}
    # Mostly +-1 so products stay in 32 bits, a few 2s, sometimes a zero or two.
    nums = [rng.choice([-1, 1]) for _ in range(n)]
    for i in rng.sample(range(n), 25):
        nums[i] = rng.choice([-2, 2])
    for i in rng.sample(range(n), rng.choice([0, 0, 1, 2])):
        nums[i] = 0
    return {"nums": nums}
