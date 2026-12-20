def gen(rng, sz):
    if sz == "small":
        n = rng.randint(1, 8)
        calls = [[] for _ in range(n)]
        order = rng.sample(range(n), n)  # edges go "forward" in this order: a DAG
        for _ in range(rng.randint(0, 12)):
            i, j = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
            if i != j:
                calls[order[i]].append(order[j])
        for _ in range(rng.choice([0, 1, 1, 2, 2])):  # backward edges: maybe loops
            a, b = rng.randrange(n), rng.randrange(n)
            calls[order[max(a, b)]].append(order[min(a, b)])
        for c in calls:
            rng.shuffle(c)
        return {"n": n, "calls": calls}
    n = 200_000
    order = rng.sample(range(n), n)
    calls = [[] for _ in range(n)]
    kind = rng.choice(["chain", "chain-loop", "forest"])
    if kind.startswith("chain"):  # one call chain through everything: very deep DFS
        for i in range(n - 1):
            calls[order[i]].append(order[i + 1])
    for _ in range(200_000):
        i, j = sorted(rng.sample(range(n), 2))
        calls[order[i]].append(order[j])
    if kind == "chain-loop":  # one loop somewhere in the middle: everything upstream is unsafe
        j = rng.randrange(n // 3, n)
        i = rng.randrange(n // 3, j)
        calls[order[j]].append(order[i])
    elif kind == "forest":  # a few scattered short loops
        for _ in range(20):
            j = rng.randrange(1, n)
            i = rng.randrange(max(0, j - 5), j)
            calls[order[j]].append(order[i])
    for c in calls:
        rng.shuffle(c)
    return {"n": n, "calls": calls}
