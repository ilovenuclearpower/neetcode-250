def gen(rng, sz):
    # The top k values get counts strictly above everyone else's, so the answer is unique.
    if sz == "small":
        m = rng.randint(1, 5)
        values = rng.sample(range(-6, 7), m)
        k = rng.randint(1, m)
        top, rest = (3, 5), (1, 2)
    else:
        m = 8_000
        values = rng.sample(range(-10**4, 10**4 + 1), m)
        k = rng.randint(1, 2_000)
        top, rest = (50, 100), (1, 40)
    nums = []
    for i, v in enumerate(values):
        nums += [v] * rng.randint(*(top if i < k else rest))
    rng.shuffle(nums)
    return {"nums": nums, "k": k}
