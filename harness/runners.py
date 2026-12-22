"""Building and running solutions in each language.

Every language gets the same cases and returns the same canonical answers,
so the grader never needs to know which language it is talking to.
"""
from __future__ import annotations

import json
import os
import resource
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from . import codegen
from .spec import ROOT, Problem
from .wiretypes import Ty, decode, encode

BUILD = ROOT / ".build"
STUB_MARK = "neet: replace me"
MARK = "@@NEET@@ "  # starts every answer line; anything else on stdout is the solution's own output


@dataclass
class RunResult:
    outs: list = field(default_factory=list)   # canonical answer per finished case
    ns: list = field(default_factory=list)     # time your code took, per case
    status: str = "ok"                         # ok | compile | runtime | timeout
    detail: str = ""                           # compiler or crash output
    logs: list = field(default_factory=list)   # what your code printed, per finished case
    tail_log: str = ""                         # printed after the last finished case (the crash case)
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return self.status == "ok"


# ------------------------------------------------------------------ helpers

def solution_file(prob: Problem, lang: str, role: str = "solution") -> Path:
    d = prob.dir
    return {
        "python": d / "python" / f"{role}.py",
        "rust": d / "rust" / "src" / "solution.rs",
        "java": d / "java" / "Solution.java",
        "cpp": d / "cpp" / "solution.hpp",
    }[lang]


def _raise_stack() -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    want = 1 << 30
    if hard != resource.RLIM_INFINITY:
        want = min(want, hard)
    try:
        resource.setrlimit(resource.RLIMIT_STACK, (want, hard))
    except (ValueError, OSError):
        pass


def _write_if_changed(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def _stale(target: Path, sources: list[Path]) -> bool:
    if not target.exists():
        return True
    t = target.stat().st_mtime
    return any(s.stat().st_mtime > t for s in sources)


def _tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"`{name}` is not on PATH. Rebuild your NixOS config or enter `nix develop`.")
    return path


# ------------------------------------------------------------- wire framing

def wire_input(prob: Problem, inputs: list) -> str:
    spec = prob.spec
    out = [str(len(inputs))]
    for inp in inputs:
        if spec.kind == "function":
            for p in spec.method.params:
                encode(p.ty, inp[p.name], out)
        elif spec.kind == "design":
            idx = {m.name: i for i, m in enumerate(spec.methods)}
            by_name = {m.name: m for m in spec.methods}
            out.append(str(len(inp["ops"])))
            for p, v in zip(spec.ctor, inp["args"][0]):
                encode(p.ty, v, out)
            for op, args in zip(inp["ops"][1:], inp["args"][1:]):
                out.append(str(idx[op]))
                for p, v in zip(by_name[op].params, args):
                    encode(p.ty, v, out)
        else:
            for p in spec.encode.params:
                encode(p.ty, inp[p.name], out)
    return " ".join(out) + "\n"


def parse_line(prob: Problem, inp, line: str):
    spec = prob.spec
    toks = line.split()
    assert toks and toks[0] == "OK" and toks[-1].startswith("@"), f"bad driver output: {line[:200]}"
    ns = int(toks[-1][1:])
    it = iter(toks[1:-1])
    if spec.kind == "function":
        vals = [decode(t, it) for t in spec.emit_types()]
        return (vals[0] if len(vals) == 1 else vals), ns
    if spec.kind == "design":
        by_name = {m.name: m for m in spec.methods}
        res = [None]
        for op in inp["ops"][1:]:
            rt = by_name[op].returns
            if rt.kind == "void":
                next(it)
                res.append(None)
            else:
                res.append(decode(rt, it))
        return res, ns
    return decode(spec.decode.returns, it), ns


# ------------------------------------------------------------------ builders

def build(prob: Problem, lang: str, optimized: bool = True) -> tuple[Optional[list[str]], str]:
    """Returns (command to run, "") or (None, compiler output)."""
    if lang == "rust":
        return _build_rust(prob)
    if lang == "java":
        return _build_java(prob)
    if lang == "cpp":
        return _build_cpp(prob, optimized)
    raise ValueError(lang)


def _build_rust(prob: Problem):
    src = prob.dir / "rust" / "src"
    rel = os.path.relpath(ROOT / "runtime" / "rust" / "neet_rt.rs", src)
    _write_if_changed(src / "main.rs", codegen.RustGen().driver(prob, rel))
    r = subprocess.run(
        [_tool("cargo"), "build", "--release", "--offline", "--quiet", "--color", "always", "-p", prob.rust_crate],
        cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr
    return [str(ROOT / "target" / "release" / prob.rust_crate)], ""


def _build_java(prob: Problem):
    gen = BUILD / "gen" / str(prob.lc) / "java" / "Main.java"
    _write_if_changed(gen, codegen.JavaGen().driver(prob))
    out = BUILD / "java" / str(prob.lc)
    srcs = sorted((ROOT / "runtime" / "java").glob("*.java")) + [prob.dir / "java" / "Solution.java", gen]
    if "'RandomList'" in repr(prob.spec):
        srcs.insert(0, ROOT / "runtime" / "java" / "extra" / "Node.java")
    stamp = out / ".stamp"
    if _stale(stamp, srcs):
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        r = subprocess.run([_tool("javac"), "-encoding", "UTF-8", "-Xlint:none", "-d", str(out), *map(str, srcs)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, r.stderr + r.stdout
        stamp.touch()
    return [_tool("java"), "-Xss512m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=4", "-cp", str(out), "Main"], ""


def _build_cpp(prob: Problem, optimized: bool):
    gen = BUILD / "gen" / str(prob.lc) / "cpp" / "main.cpp"
    _write_if_changed(gen, codegen.CppGen().driver(prob))
    variant = "opt" if optimized else "san"
    exe = BUILD / "cpp" / str(prob.lc) / variant / "main"
    rt = ROOT / "runtime" / "cpp"
    srcs = [gen, prob.dir / "cpp" / "solution.hpp", *sorted(rt.glob("*.hpp"))]
    if _stale(exe, srcs):
        exe.parent.mkdir(parents=True, exist_ok=True)
        flags = ["-O2"] if optimized else ["-O1", "-g", "-fsanitize=address,undefined", "-fno-omit-frame-pointer"]
        cxx = os.environ.get("CXX") or "g++"
        r = subprocess.run([_tool(cxx), "-std=c++20", "-Wall", "-Wno-unused", *flags,
                            "-I", str(rt), "-I", str(prob.dir / "cpp"), str(gen), "-o", str(exe)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, r.stderr
    return [str(exe)], ""


# ------------------------------------------------------------------- running

def run(prob: Problem, lang: str, inputs: list, timeout: float, role: str = "solution",
        optimized: bool = True) -> RunResult:
    if not inputs:
        return RunResult()
    if lang == "python":
        cmd = [sys.executable, str(ROOT / "harness" / "pyworker.py"), str(solution_file(prob, "python", role))]
        payload = json.dumps(inputs)
    else:
        cmd, err = build(prob, lang, optimized)
        if cmd is None:
            return RunResult(status="compile", detail=err)
        payload = wire_input(prob, inputs)

    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0:abort_on_error=0",
               UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=1", PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run(cmd, input=payload, capture_output=True, text=True, timeout=timeout,
                           preexec_fn=_raise_stack, env=env)
        stdout, stderr, code, timed_out = p.stdout, p.stderr, p.returncode, False
    except subprocess.TimeoutExpired as e:
        stdout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        code, timed_out = None, True

    res = RunResult(stderr=stderr)
    printed: list[str] = []
    for line in stdout.splitlines():
        at = line.find(MARK)
        if at < 0:
            printed.append(line)
            continue
        if at > 0:
            printed.append(line[:at])
        payload = line[at + len(MARK):]
        i = len(res.outs)
        if lang == "python":
            d = json.loads(payload)
            res.outs.append(d["out"])
            res.ns.append(d["ns"])
        else:
            out, ns = parse_line(prob, inputs[i], payload)
            res.outs.append(out)
            res.ns.append(ns)
        res.logs.append("\n".join(printed).strip("\n"))
        printed = []
    res.tail_log = "\n".join(printed).strip("\n")
    if timed_out:
        res.status, res.detail = "timeout", stderr
    elif code != 0 or len(res.outs) < len(inputs):
        res.status, res.detail = "runtime", stderr or f"exited with code {code}"
    return res
