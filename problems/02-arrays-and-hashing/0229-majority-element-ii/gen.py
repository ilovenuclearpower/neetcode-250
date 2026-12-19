def gen(rng, sz):
    n = rng.randint(1, 10) if sz == "small" else 200_000
    span = 4 if sz == "small" else 10**9
    nums = [rng.randint(-span, span) for _ in range(n)]
    # Plant zero, one or two heavy values; some land just above n/3, some just below.
    for _ in range(rng.choice([0, 1, 1, 2])):
        v = rng.randint(-span, span)
        count = max(1, n // 3 + rng.choice([-1, 0, 1, 2, n // 10]))
        for i in rng.sample(range(n), min(n, count)):
            nums[i] = v
    return {"nums": nums}
