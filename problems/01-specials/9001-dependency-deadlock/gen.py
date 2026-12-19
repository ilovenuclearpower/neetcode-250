def gen(rng, sz):
    if sz == "small":
        n = rng.randint(1, 7)
        order = rng.sample(range(n), n)
        edges = []
        for _ in range(rng.randint(0, 10)):
            i, j = sorted(rng.sample(range(n), 2)) if n > 1 else (0, 0)
            if i != j:
                edges.append([order[i], order[j]])
        if rng.random() < 0.5 and n > 0:  # add a backward edge: maybe a cycle, maybe not
            i, j = rng.randrange(n), rng.randrange(n)
            edges.append([order[max(i, j)], order[min(i, j)]])
        rng.shuffle(edges)
        return {"n": n, "edges": edges}
    # One long chain through every service plus random forward edges: a DAG.
    n = 200_000
    order = rng.sample(range(n), n)
    edges = [[order[i], order[i + 1]] for i in range(n - 1)]
    for _ in range(200_000):
        i, j = sorted(rng.sample(range(n), 2))
        edges.append([order[i], order[j]])
    if rng.random() < 0.6:  # close one loop, sometimes very long
        j = rng.randrange(1, n)
        i = rng.randrange(0, j) if rng.random() < 0.5 else 0
        edges.append([order[j], order[i]])
    rng.shuffle(edges)
    return {"n": n, "edges": edges}
