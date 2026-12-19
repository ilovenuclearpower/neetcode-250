from harness.genlib import ints, size


def _pairs(nums, target):
    seen, count = {}, 0
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def gen(rng, sz):
    if sz == "small":
        n = size(rng, sz, (2, 9), 0)
        while True:
            nums = ints(rng, n, -12, 12)
            i, j = rng.sample(range(n), 2)
            target = nums[i] + nums[j]
            if _pairs(nums, target) == 1:
                return {"nums": nums, "target": target}
    # Big input: every filler value is a multiple of 4 and the answer pair is
    # 1 mod 4, so the pair sums to 2 mod 4 and no other pair can match it.
    n = 200_000
    nums = [4 * rng.randint(-2 * 10**8, 2 * 10**8) for _ in range(n)]
    i, j = rng.sample(range(n), 2)
    nums[i] = 4 * rng.randint(-10**8, 10**8) + 1
    nums[j] = 4 * rng.randint(-10**8, 10**8) + 1
    return {"nums": nums, "target": nums[i] + nums[j]}
