def gen(rng, sz):
    if sz == "small":
        thr, cool, n, step = rng.randint(1, 3), rng.randint(1, 4), rng.randint(1, 20), 2
    else:
        thr, cool, n, step = rng.randint(1, 20), rng.randint(1, 50), 200_000, 1
    ops, args, now = ["CircuitBreaker"], [[thr, cool]], 0
    fail_rate = rng.uniform(0.2, 0.9)
    for _ in range(n):
        now += rng.randint(0, step)
        r = rng.random()
        if r < 0.45:
            ops.append("allowRequest")
            args.append([now])
        elif r < 0.9:
            ops.append("recordResult")
            args.append([rng.random() > fail_rate, now])
        else:
            ops.append("state")
            args.append([])
    return {"ops": ops, "args": args}
