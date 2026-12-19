from harness.genlib import size


def gen(rng, sz):
    n = size(rng, sz, (1, 9), 500_000)
    span = 5 if sz == "small" else 10**9
    major = rng.randint(-span, span)
    count = rng.randint(n // 2 + 1, n)
    others = [x for x in (rng.randint(-span, span) for _ in range(n - count))]
    others = [x if x != major else major + 1 for x in others]
    nums = [major] * count + others
    rng.shuffle(nums)
    return {"nums": nums}
