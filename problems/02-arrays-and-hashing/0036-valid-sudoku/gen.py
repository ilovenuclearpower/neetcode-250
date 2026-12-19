def _solved(rng):
    """A random complete Sudoku: a pattern grid with shuffled digits, rows and columns."""
    digits = rng.sample(range(1, 10), 9)
    bands = rng.sample(range(3), 3)
    rows = [b * 3 + r for b in bands for r in rng.sample(range(3), 3)]
    stacks = rng.sample(range(3), 3)
    cols = [s * 3 + c for s in stacks for c in rng.sample(range(3), 3)]
    return [[digits[(3 * (r % 3) + r // 3 + c) % 9] for c in cols] for r in rows]


def gen(rng, sz):
    grid = _solved(rng)
    keep = rng.uniform(0.15, 0.7)
    board = [[str(v) if rng.random() < keep else "." for v in row] for row in grid]
    for _ in range(rng.choice([0, 0, 1, 1, 2])):  # sometimes break it
        r, c = rng.randrange(9), rng.randrange(9)
        board[r][c] = str(rng.randint(1, 9))
    return {"board": board}
