import string

TRICKY = "#,:;|/\\ 0123456789\n\t\"'"
PRINTABLE = string.ascii_letters + string.digits + string.punctuation + " \t\n"


def gen(rng, sz):
    if sz == "small":
        n = rng.randint(0, 5)
        return {"strs": ["".join(rng.choice("ab" + TRICKY) for _ in range(rng.randint(0, 5))) for _ in range(n)]}
    return {"strs": ["".join(rng.choice(PRINTABLE) for _ in range(rng.randint(0, 199))) for _ in range(2_000)]}
