def gen(rng, sz):
    if sz == "small":
        ttl, n, keys, step = rng.randint(1, 5), rng.randint(1, 18), 4, 2
    else:
        ttl, n, keys, step = 30_000, 200_000, 50_000, 1
    ops, args, now = ["ExpiringMap"], [[ttl]], 0
    for _ in range(n):
        now += rng.randint(0, step)
        r = rng.random()
        if r < 0.45:
            ops.append("put"); args.append([rng.randint(0, keys), rng.randint(0, 10**6), now])
        elif r < 0.75:
            ops.append("get"); args.append([rng.randint(0, keys), now])
        else:
            ops.append("count"); args.append([now])
    return {"ops": ops, "args": args}
