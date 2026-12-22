def gen(rng, sz):
    n = rng.randint(1, 7) if sz == "small" else 200_000
    nums = list(range(1, n + 1))
    dup = rng.randint(1, n)
    extra = rng.randint(1, max(1, n // 3)) if sz == "small" else rng.choice([1, n // 2])
    # replace some other values with the duplicate so it appears 2+ times
    slots = [i for i in range(n) if nums[i] != dup]
    rng.shuffle(slots)
    for i in slots[:extra - 1]:
        nums[i] = dup
    nums.append(dup)
    rng.shuffle(nums)
    return {"nums": nums}
