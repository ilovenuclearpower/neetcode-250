def gen(rng, sz):
    if sz == "small":
        rows, cols, q, lo, hi = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 6), -9, 9
    else:
        rows, cols, q, lo, hi = 1000, 1000, 100_000, -1000, 1000
    matrix = [[rng.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]
    ops, args = ["NumMatrix"], [[matrix]]
    for _ in range(q):
        r1, r2 = sorted(rng.randint(0, rows - 1) for _ in range(2))
        c1, c2 = sorted(rng.randint(0, cols - 1) for _ in range(2))
        ops.append("sumRegion")
        args.append([r1, c1, r2, c2])
    return {"ops": ops, "args": args}
