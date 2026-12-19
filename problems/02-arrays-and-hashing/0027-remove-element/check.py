def check(inp, got, exp):
    k, nums = got
    want = [x for x in inp["nums"] if x != inp["val"]]
    if k != len(want):
        return f"returned k = {k}, but {len(want)} elements are not val"
    if len(nums) != len(inp["nums"]):
        return "nums changed length; modify it in place instead"
    if sorted(nums[:k]) != sorted(want):
        return f"the first k elements of nums are {nums[:k]}, but should be {want} in some order"
    return True
