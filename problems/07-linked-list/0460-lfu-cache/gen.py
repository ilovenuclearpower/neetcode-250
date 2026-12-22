def gen(rng, sz):
    if sz == "small":
        cap, n, keys = rng.randint(1, 3), rng.randint(1, 16), 5
    else:
        cap, n, keys = 20_000, 200_000, 60_000
    ops, args = ["LFUCache"], [[cap]]
    for _ in range(n):
        if rng.random() < 0.5:
            ops.append("put"); args.append([rng.randint(0, keys), rng.randint(0, 10**6)])
        else:
            k = rng.randint(0, keys) if rng.random() < 0.6 else rng.randint(0, keys // 10)
            ops.append("get"); args.append([k])
    return {"ops": ops, "args": args}
