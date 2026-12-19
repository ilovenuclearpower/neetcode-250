def gen(rng, sz):
    n = rng.randint(1, 10) if sz == "small" else 200_000
    hi = 3 if sz == "small" else 1000
    nums = [rng.randint(-hi, hi) for _ in range(n)]
    i = rng.randrange(n)
    j = rng.randint(i, min(n - 1, i + 50))
    k = sum(nums[i:j + 1]) if rng.random() < 0.8 else rng.randint(-10, 10)
    return {"nums": nums, "k": k}
