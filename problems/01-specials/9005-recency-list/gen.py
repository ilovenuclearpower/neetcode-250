def gen(rng, sz):
    n, keys = (rng.randint(1, 18), 6) if sz == "small" else (200_000, 50_000)
    ops, args = ["RecencyList"], [[]]
    for _ in range(n):
        r = rng.random()
        if r < 0.55:
            ops.append("touch"); args.append([rng.randint(0, keys)])
        elif r < 0.75:
            ops.append("remove"); args.append([rng.randint(0, keys)])
        elif r < 0.92:
            ops.append("popOldest"); args.append([])
        else:
            ops.append("size"); args.append([])
    return {"ops": ops, "args": args}
