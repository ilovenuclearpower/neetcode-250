METHODS = ["enQueue", "deQueue", "Front", "Rear", "isEmpty", "isFull"]


def gen(rng, sz):
    k, n = (rng.randint(1, 4), rng.randint(1, 20)) if sz == "small" else (100_000, 200_000)
    ops, args = ["MyCircularQueue"], [[k]]
    bias = 0.5 if sz == "small" else rng.choice([0.45, 0.6])
    for _ in range(n):
        r = rng.random()
        if r < bias:
            ops.append("enQueue"); args.append([rng.randint(0, 1000)])
        elif r < bias + 0.3:
            ops.append("deQueue"); args.append([])
        else:
            ops.append(rng.choice(METHODS[2:])); args.append([])
    return {"ops": ops, "args": args}
