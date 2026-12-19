def gen(rng, sz):
    n = rng.randint(1, 15) if sz == "small" else 200_000
    hi = 6 if sz == "small" else 10**6
    ops, args = ["MyHashSet"], [[]]
    for _ in range(n):
        ops.append(rng.choice(["add", "add", "remove", "contains", "contains"]))
        args.append([rng.randint(0, hi)])
    return {"ops": ops, "args": args}
