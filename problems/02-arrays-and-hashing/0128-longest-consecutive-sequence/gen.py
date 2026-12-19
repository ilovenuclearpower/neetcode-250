def gen(rng, sz):
    if sz == "small":
        return {"nums": [rng.randint(-6, 6) for _ in range(rng.randint(0, 10))]}
    n = 200_000
    if rng.random() < 0.5:  # one long shuffled run plus noise
        start = rng.randint(-10**9, 10**9 - n)
        nums = list(range(start, start + n - 1000)) + [rng.randint(-10**9, 10**9) for _ in range(1000)]
    else:
        nums = [rng.randint(-10**6, 10**6) for _ in range(n)]
    rng.shuffle(nums)
    return {"nums": nums}
