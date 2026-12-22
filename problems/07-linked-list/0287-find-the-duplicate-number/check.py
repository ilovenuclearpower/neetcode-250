def check(inp, got, exp):
    ret, nums = got
    if nums != inp["nums"]:
        return "nums was modified. Leave it exactly as you got it (that's the rule here)."
    seen = set()
    for x in inp["nums"]:
        if x in seen:
            dup = x
            break
        seen.add(x)
    if ret != dup:
        return f"returned {ret}, but the duplicate is {dup}"
    return True
