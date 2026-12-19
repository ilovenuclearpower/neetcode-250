def gen(rng, sz):
    if sz == "small":
        return {"nums": [rng.randint(-3, 8) for _ in range(rng.randint(1, 9))]}
    n = 500_000
    nums = list(range(1, n + 1))
    # Knock out a few values and fill the holes with junk: negatives, duplicates, huge numbers.
    for i in rng.sample(range(n), rng.randint(0, 5)):
        nums[i] = rng.choice([-rng.randint(1, 2**31), rng.randint(n + 1, 2**31 - 1), rng.randint(1, n)])
    rng.shuffle(nums)
    return {"nums": nums}
