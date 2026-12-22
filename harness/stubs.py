"""Creates the files you fill in for each problem, from its spec.toml.

Existing files are never overwritten, so `neet sync` is always safe to run.
Every placeholder contains the text "neet: replace me". The grader treats a
file as not started only while it is still exactly the generated stub; once
edited it is graded, and a leftover placeholder line is pointed out on failure.
"""
from __future__ import annotations

import os
from pathlib import Path

from .codegen import JavaGen, CppGen, RustGen, snake
from .spec import ROOT, Catalog, Method, Param, Problem, Spec
from .wiretypes import Ty

MARK = "neet: replace me"


# ---------------------------------------------------------------- Python

def py_ty(t: Ty) -> str:
    if t.is_seq:
        return f"List[{py_ty(t.elem)}]"
    if t.kind in ("ListNode", "TreeNode"):
        return f"Optional[{t.kind}]"
    if t.kind == "CycleList":
        return "Optional[ListNode]"
    if t.kind == "RandomList":
        return "'Optional[Node]'"
    return {"int": "int", "long": "int", "double": "float", "bool": "bool", "string": "str", "char": "str",
            "void": "None"}[t.kind]


def _uses_nodes(spec: Spec) -> list[str]:
    text = repr(spec)
    names = [n for n in ("ListNode", "TreeNode") if f"'{n}'" in text]
    if "'CycleList'" in text and "ListNode" not in names:
        names.append("ListNode")
    if "'RandomList'" in text:
        names.append("Node")
    return names


def _py_sig(m: Method, name: str | None = None) -> str:
    args = "".join(f", {p.name}: {py_ty(p.ty)}" for p in m.params)
    return f"def {name or m.name}(self{args}) -> {py_ty(m.returns)}:"


def python_stub(prob: Problem, role: str) -> str:
    spec = prob.spec
    head = ["from typing import List, Optional"]
    nodes = _uses_nodes(spec)
    if nodes:
        head.append(f"from neet import {', '.join(nodes)}")
    if role == "brute":
        doc = ('"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.\n\n'
               'The grader uses this as the answer key for thousands of random tests,\n'
               'so make it simple enough that you trust it."""')
    else:
        doc = '"""Optimal solution. Write notes.md before you translate it."""'
    lines = [doc, "", *head, "", ""]
    todo = f'        raise NotImplementedError("{MARK}")'
    if spec.kind == "function":
        m = spec.method
        lines.append("class Solution:")
        muts = [p.name for p in m.params if p.mut]
        lines.append(f"    {_py_sig(m)}")
        if muts:
            lines.append(f'        """Modify {", ".join(muts)} in place."""')
        lines.append(todo)
    elif spec.kind == "design":
        lines.append(f"class {spec.cls}:")
        ctor = Method("__init__", spec.ctor, Ty("void"))
        for m in [ctor, *spec.methods]:
            lines.append(f"    {_py_sig(m)}")
            lines.append(todo)
            lines.append("")
        lines.pop()
    else:
        lines.append(f"class {spec.cls}:")
        for m in (spec.encode, spec.decode):
            lines.append(f"    {_py_sig(m)}")
            lines.append(todo)
            lines.append("")
        lines.pop()
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- Rust

def rust_stub(prob: Problem) -> str:
    g = RustGen()
    spec = prob.spec
    todo = f'        todo!("{MARK}")'

    def sig(m: Method, self_kind: str | None) -> str:
        args = [f"{snake(p.name)}: {'&mut ' if p.mut else ''}{g.ty(p.ty)}" for p in m.params]
        if self_kind:
            args.insert(0, self_kind)
        ret = "" if m.returns.kind == "void" else f" -> {g.ty(m.returns)}"
        return f"    pub fn {snake(m.name)}({', '.join(args)}){ret} {{"

    out = ["use super::*; // neet: connects this file to the test driver. Leave this line out on LeetCode.", ""]
    if spec.kind == "function":
        out += ["impl Solution {", sig(spec.method, None), todo, "    }", "}"]
    else:
        methods = spec.methods if spec.kind == "design" else [spec.encode, spec.decode]
        ctor = spec.ctor if spec.kind == "design" else []
        out += [f"pub struct {spec.cls} {{", "    // your fields here", "}", "", f"impl {spec.cls} {{"]
        cargs = ", ".join(f"{snake(p.name)}: {g.ty(p.ty)}" for p in ctor)
        out += [f"    pub fn new({cargs}) -> Self {{", todo, "    }"]
        for m in methods:
            mutates = m.mutates if m.mutates is not None else m.returns.kind == "void"
            self_kind = "&mut self" if spec.kind == "design" and mutates else "&self"
            out += ["", sig(m, self_kind), todo, "    }"]
        out.append("}")
    return "\n".join(out) + "\n"


def cargo_toml(prob: Problem) -> str:
    return f"""[package]
name = "{prob.rust_crate}"
version = "0.1.0"
edition = "2021"
publish = false

[[bin]]
name = "{prob.rust_crate}"
path = "src/main.rs"
"""


# ---------------------------------------------------------------- Java

def java_stub(prob: Problem) -> str:
    g = JavaGen()
    spec = prob.spec
    todo = f'        throw new UnsupportedOperationException("{MARK}");'

    def sig(m: Method) -> str:
        args = ", ".join(f"{g.ty(p.ty)} {p.name}" for p in m.params)
        ret = "void" if m.returns.kind == "void" else g.ty(m.returns)
        return f"    public {ret} {m.name}({args}) {{"

    out = ["import java.util.*;", ""]
    if spec.kind == "function":
        out += ["class Solution {", sig(spec.method), todo, "    }", "}"]
    else:
        methods = spec.methods if spec.kind == "design" else [spec.encode, spec.decode]
        ctor = spec.ctor if spec.kind == "design" else []
        cargs = ", ".join(f"{g.ty(p.ty)} {p.name}" for p in ctor)
        out += [f"class {spec.cls} {{", f"    public {spec.cls}({cargs}) {{", todo, "    }"]
        for m in methods:
            out += ["", sig(m), todo, "    }"]
        out.append("}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- C++

def cpp_param(g: CppGen, p: Param) -> str:
    t = g.ty(p.ty)
    if p.ty.is_seq:
        return f"{t}& {p.name}"
    return f"{t} {p.name}"


def cpp_stub(prob: Problem) -> str:
    g = CppGen()
    spec = prob.spec
    todo = f'        throw logic_error("{MARK}");'

    def sig(m: Method) -> str:
        args = ", ".join(cpp_param(g, p) for p in m.params)
        ret = "void" if m.returns.kind == "void" else g.ty(m.returns)
        return f"    {ret} {m.name}({args}) {{"

    out = ["#pragma once",
           '#include "neet_prelude.hpp"  // neet: what LeetCode includes for you. Leave this out on LeetCode.']
    if "Node" in _uses_nodes(spec):
        out.append('#include "neet_node.hpp"     // neet: LeetCode defines this Node class for you. Leave this out too.')
    out.append("")
    if spec.kind == "function":
        out += ["class Solution {", "public:", sig(spec.method), todo, "    }", "};"]
    else:
        methods = spec.methods if spec.kind == "design" else [spec.encode, spec.decode]
        ctor = spec.ctor if spec.kind == "design" else []
        cargs = ", ".join(cpp_param(g, p) for p in ctor)
        out += [f"class {spec.cls} {{", "public:", f"    {spec.cls}({cargs}) {{", todo, "    }"]
        for m in methods:
            out += ["", sig(m), todo, "    }"]
        out.append("};")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- notes

NOTES_SECTIONS = ["Pattern", "Key insight", "Brute force vs optimal", "Complexity", "Edge cases"]


def notes_stub(prob: Problem) -> str:
    return f"""# {prob.title}: my notes

Fill this in after your optimal Python passes and before you translate.
Write it for yourself in a month. The grader only checks that every
section has something in it; the quiz is with Claude.

## Pattern
<!-- Which technique is this? e.g. hash map lookup, two pointers, prefix sums -->

## Key insight
<!-- One or two sentences: why does the optimal solution work? -->

## Brute force vs optimal
<!-- What does the brute force waste, and how does the optimal avoid it? -->

## Complexity
- Time:
- Space:

## Edge cases
<!-- Which inputs could break it, and how does your code handle them? -->
"""


# ---------------------------------------------------------------- sync

def _write_new(path: Path, text: str, created: list[Path]) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    created.append(path)


def sync_problem(prob: Problem) -> list[Path]:
    created: list[Path] = []
    d = prob.dir
    if prob.spec.brute:
        _write_new(d / "python" / "brute.py", python_stub(prob, "brute"), created)
    _write_new(d / "python" / "solution.py", python_stub(prob, "solution"), created)
    skip = prob.spec.skip
    if "rust" not in skip:
        _write_new(d / "rust" / "Cargo.toml", cargo_toml(prob), created)
        _write_new(d / "rust" / "src" / "solution.rs", rust_stub(prob), created)
    if "java" not in skip:
        _write_new(d / "java" / "Solution.java", java_stub(prob), created)
    if "cpp" not in skip:
        _write_new(d / "cpp" / "solution.hpp", cpp_stub(prob), created)
    _write_new(d / "notes.md", notes_stub(prob), created)
    # jdtls treats java/ as a standalone project, so it needs LeetCode's
    # node classes next to Solution.java to resolve them.
    for node in _uses_nodes(prob.spec) if "java" not in skip else []:
        link = d / "java" / f"{node}.java"
        src = ROOT / "runtime" / "java" / f"{node}.java"
        if not src.exists():
            src = ROOT / "runtime" / "java" / "extra" / f"{node}.java"
        if not link.exists() and not link.is_symlink():
            link.symlink_to(os.path.relpath(src, link.parent))
            created.append(link)
    # The Rust driver is regenerated on every build; writing it now lets
    # rust-analyzer see the crate before the first build.
    from .runners import _write_if_changed
    if "rust" in skip:
        return created
    src = d / "rust" / "src"
    rel = os.path.relpath(ROOT / "runtime" / "rust" / "neet_rt.rs", src)
    _write_if_changed(src / "main.rs", RustGen().driver(prob, rel))
    return created


def sync_all() -> list[Path]:
    cat = Catalog()
    created: list[Path] = []
    for p in cat.problems:
        if p.ready:
            created += sync_problem(p)
    return created
