from harness.genlib import size


def gen(rng, sz):
    n = size(rng, sz, (1, 10), 200_000)
    if sz == "small":
        return {"nums": [rng.randint(-15, 15) for _ in range(n)]}
    # Big inputs: all distinct (so you can't stop early), maybe one duplicate at the very end.
    nums = rng.sample(range(-10**9, 10**9), n)
    if rng.random() < 0.5:
        nums[-1] = nums[rng.randrange(n - 1)]
    return {"nums": nums}
