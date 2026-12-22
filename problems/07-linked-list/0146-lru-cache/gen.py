def gen(rng, sz):
    if sz == "small":
        cap, n, keys = rng.randint(1, 3), rng.randint(1, 16), 5
    else:
        cap, n, keys = 20_000, 200_000, 60_000
    ops, args = ["LRUCache"], [[cap]]
    for _ in range(n):
        if rng.random() < 0.5:
            ops.append("put"); args.append([rng.randint(0, keys), rng.randint(0, 10**6)])
        else:
            ops.append("get"); args.append([rng.randint(0, keys)])
    return {"ops": ops, "args": args}
