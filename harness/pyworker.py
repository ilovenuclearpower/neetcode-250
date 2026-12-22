"""Runs a Python solution file on a batch of cases in a separate process.

Usage: python3 pyworker.py <solution.py>   (cases arrive as JSON on stdin)

Each case is answered with one line: @@NEET@@ {"out": ..., "ns": ...}.
Anything else on stdout is your own print() output.
A crash prints the traceback to stderr and exits non-zero; the number of
lines already printed tells the grader which case it was.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "runtime" / "python"))
sys.path.insert(0, str(ROOT))

from neet.structs import (list_to_values, random_list_to_values, tree_to_values,  # noqa: E402
                          values_to_cycle_list, values_to_list, values_to_random_list, values_to_tree)
from harness.spec import load_spec  # noqa: E402
from harness.wiretypes import Ty  # noqa: E402


# Input nodes of a RandomList, poisoned before the copy is read back (see structs).
_random_inputs: list = []


def to_py(t: Ty, v):
    if v is None:
        return None
    if t.kind == "CycleList":
        return values_to_cycle_list(v[0], v[1])
    if t.kind == "RandomList":
        head, nodes = values_to_random_list(v)
        _random_inputs.extend(nodes)
        return head
    if t.kind == "ListNode":
        return values_to_list(v)
    if t.kind == "TreeNode":
        return values_to_tree(v)
    if t.is_seq:
        return [to_py(t.elem, x) for x in v]
    return v


def from_py(t: Ty, v):
    if t.kind == "void":
        return None
    if t.kind == "RandomList":
        out = random_list_to_values(v, _random_inputs)
        _random_inputs.clear()
        return out
    if v is None:
        return None
    if t.kind == "ListNode":
        return list_to_values(v)
    if t.kind == "TreeNode":
        return tree_to_values(v)
    if t.is_seq:
        return [from_py(t.elem, x) for x in v]
    if t.kind == "double":
        return float(v)
    if t.kind in ("int", "long") and isinstance(v, bool):
        return int(v)
    return v


def main() -> None:
    sol_path = Path(sys.argv[1]).resolve()
    spec = load_spec(sol_path.parent.parent / "spec.toml")
    mod_spec = importlib.util.spec_from_file_location("solution_under_test", sol_path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    cases = json.load(sys.stdin)
    out = sys.stdout

    for case in cases:
        _random_inputs.clear()
        if spec.kind == "function":
            m = spec.method
            args = [to_py(p.ty, case[p.name]) for p in m.params]
            sol = mod.Solution()
            fn = getattr(sol, m.name)
            t0 = time.perf_counter_ns()
            ret = fn(*args)
            ns = time.perf_counter_ns() - t0
            idx = {p.name: i for i, p in enumerate(m.params)}
            vals = []
            for e, t in zip(spec.emit, spec.emit_types()):
                vals.append(from_py(t, ret) if e == "return" else from_py(t, args[idx[e]]))
            result = vals[0] if len(vals) == 1 else vals
        elif spec.kind == "design":
            ops, argss = case["ops"], case["args"]
            methods = {m.name: m for m in spec.methods}
            cls = getattr(mod, spec.cls)
            t0 = time.perf_counter_ns()
            obj = cls(*[to_py(p.ty, a) for p, a in zip(spec.ctor, argss[0])])
            ns = time.perf_counter_ns() - t0
            result = [None]
            for op, a in zip(ops[1:], argss[1:]):
                m = methods[op]
                args = [to_py(p.ty, x) for p, x in zip(m.params, a)]
                t0 = time.perf_counter_ns()
                r = getattr(obj, op)(*args)
                ns += time.perf_counter_ns() - t0
                result.append(from_py(m.returns, r))
        else:
            e, d = spec.encode, spec.decode
            codec = getattr(mod, spec.cls)()
            args = [to_py(p.ty, case[p.name]) for p in e.params]
            t0 = time.perf_counter_ns()
            enc = getattr(codec, e.name)(*args)
            ret = getattr(codec, d.name)(enc)
            ns = time.perf_counter_ns() - t0
            result = from_py(d.returns, ret)
        # The marker lets your own print() output share stdout with the grader.
        out.write("\n@@NEET@@ " + json.dumps({"out": result, "ns": ns}) + "\n")
        out.flush()


if __name__ == "__main__":
    # Deep recursion is normal in these problems; give it room like LeetCode does.
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(512 * 1024 * 1024)
    failed = []

    def target():
        try:
            main()
        except BaseException:
            import traceback
            traceback.print_exc()
            failed.append(True)

    th = threading.Thread(target=target)
    th.start()
    th.join()
    sys.exit(1 if failed else 0)
