def check(inp, got, exp):
    n = inp["n"]
    edges = {(a, b) for a, b in inp["edges"]}
    if not got:
        if exp:
            return f"you returned [] but there is a cycle, for example {exp}"
        return True
    if any(not (0 <= v < n) for v in got):
        return "your cycle names a service outside 0..n-1"
    if len(set(got)) != len(got):
        return "a service appears twice in your cycle"
    for i, v in enumerate(got):
        w = got[(i + 1) % len(got)]
        if (v, w) not in edges:
            return f"{v} doesn't depend on {w}, so this isn't a cycle"
    return True
