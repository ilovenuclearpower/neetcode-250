def gen(rng, sz):
    n = rng.randint(1, 15) if sz == "small" else 200_000
    hi = 6 if sz == "small" else 10**6
    ops, args = ["MyHashMap"], [[]]
    for _ in range(n):
        op = rng.choice(["put", "put", "get", "get", "remove"])
        ops.append(op)
        args.append([rng.randint(0, hi), rng.randint(0, 10**6)] if op == "put" else [rng.randint(0, hi)])
    return {"ops": ops, "args": args}
