def gen(rng, sz):
    if sz == "small":
        cap, ttl, n, keys, step = rng.randint(1, 3), rng.randint(1, 6), rng.randint(1, 15), 4, 2
    else:
        cap, ttl, n, keys, step = 20_000, 50_000, 200_000, 50_000, 1
    ops, args, now = ["TTLCache"], [[cap, ttl]], 0
    for _ in range(n):
        now += rng.randint(0, step)
        if rng.random() < 0.5:
            ops.append("put")
            args.append([rng.randint(0, keys), rng.randint(0, 10**6), now])
        else:
            ops.append("get")
            args.append([rng.randint(0, keys), now])
    return {"ops": ops, "args": args}
