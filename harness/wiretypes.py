"""The type grammar shared by every language, and the wire codec.

A spec type is a string:
    int long double bool string char     primitives
    T[]                                  array (Java T[], Rust Vec<T>, C++ vector<T>)
    List<T>                              list  (Java List<Boxed>, Rust Vec<T>, C++ vector<T>)
    ListNode  TreeNode                   LeetCode's linked list and binary tree
    CycleList                            a ListNode whose tail may link back:
                                         canonical [values, pos], pos -1 = no cycle
    RandomList                           138's Node(val, next, random):
                                         canonical [[val, random_index or null], ...]
    void

Inside the grader every value has a "canonical" Python form that is plain
JSON: ints, floats, bools, strings (a char is a 1-char string), lists, and
None. A ListNode is its list of values; a TreeNode is its level-order list
with None for gaps and trailing Nones trimmed, which is how LeetCode
prints them.

The wire format between the grader and a compiled driver is documented in
runtime/rust/neet_rt.rs.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional

PRIMS = ("int", "long", "double", "bool", "string", "char")
NODES = ("ListNode", "TreeNode", "CycleList", "RandomList")


@dataclass(frozen=True)
class Ty:
    kind: str  # a prim, "array", "list", "ListNode", "TreeNode" or "void"
    elem: Optional["Ty"] = None

    @property
    def is_seq(self) -> bool:
        return self.kind in ("array", "list")

    def mangle(self) -> str:
        """A name usable as an identifier, e.g. int[][] -> arr_arr_int."""
        if self.kind == "array":
            return "arr_" + self.elem.mangle()
        if self.kind == "list":
            return "list_" + self.elem.mangle()
        return self.kind

    def __str__(self) -> str:
        if self.kind == "array":
            return f"{self.elem}[]"
        if self.kind == "list":
            return f"List<{self.elem}>"
        return self.kind


def parse(s: str) -> Ty:
    s = s.strip()
    if s.endswith("[]"):
        return Ty("array", parse(s[:-2]))
    if s.startswith("List<") and s.endswith(">"):
        return Ty("list", parse(s[5:-1]))
    if s in PRIMS or s in NODES or s == "void":
        return Ty(s)
    raise ValueError(f"unknown type {s!r}")


def composites(t: Ty, acc: Optional[list] = None) -> list[Ty]:
    """Every sequence type nested in t, innermost first, without repeats."""
    acc = [] if acc is None else acc
    if t.is_seq:
        composites(t.elem, acc)
        if t not in acc:
            acc.append(t)
    return acc


# ---------------------------------------------------------------- wire codec

def encode(t: Ty, v, out: list[str]) -> None:
    k = t.kind
    if k in ("int", "long"):
        out.append(str(int(v)))
    elif k == "double":
        out.append(repr(float(v)))
    elif k == "bool":
        out.append("1" if v else "0")
    elif k == "char":
        out.append(str(ord(v)))
    elif k == "string":
        out.append("s" + v.encode("utf-8").hex())
    elif t.is_seq or k == "ListNode":
        elem = t.elem if t.is_seq else Ty("int")
        out.append(str(len(v)))
        for x in v:
            encode(elem, x, out)
    elif k == "TreeNode":
        out.append(str(len(v)))
        out.extend("#" if x is None else str(int(x)) for x in v)
    elif k == "CycleList":
        vals, pos = v
        out.append(str(len(vals)))
        out.extend(str(int(x)) for x in vals)
        out.append(str(int(pos)))
    elif k == "RandomList":
        out.append(str(len(v)))
        for val, rnd in v:
            out.append(str(int(val)))
            out.append("#" if rnd is None else str(int(rnd)))
    else:
        raise ValueError(f"cannot encode {t}")


def decode(t: Ty, it: Iterator[str]):
    k = t.kind
    tok = next(it)
    if k in ("int", "long"):
        return int(tok)
    if k == "double":
        return float(tok)
    if k == "bool":
        return tok == "1"
    if k == "char":
        return chr(int(tok))
    if k == "string":
        if tok == "#":
            return None
        return bytes.fromhex(tok[1:]).decode("utf-8", errors="replace")
    if t.is_seq or k == "ListNode":
        elem = t.elem if t.is_seq else Ty("int")
        return [decode(elem, it) for _ in range(int(tok))]
    if k == "TreeNode":
        vals = []
        for _ in range(int(tok)):
            x = next(it)
            vals.append(None if x == "#" else int(x))
        return vals
    if k == "CycleList":
        vals = [int(next(it)) for _ in range(int(tok))]
        return [vals, int(next(it))]
    if k == "RandomList":
        out = []
        for _ in range(int(tok)):
            val, rnd = int(next(it)), next(it)
            out.append([val, None if rnd == "#" else int(rnd)])
        return out
    raise ValueError(f"cannot decode {t}")


def normalize(t: Ty, v):
    """Coerce a hand-written JSON value to canonical form (e.g. trim trees)."""
    if v is None:
        return None
    k = t.kind
    if t.is_seq:
        return [normalize(t.elem, x) for x in v]
    if k == "TreeNode":
        v = list(v)
        while v and v[-1] is None:
            v.pop()
        return v
    if k == "double":
        return float(v)
    return v
