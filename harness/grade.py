"""The grader: runs each stage's tiers of tests and reports what passed.

Stages, in order:
    brute    python/brute.py passes the hand-written cases
    optimal  python/solution.py passes the hand-written cases, agrees with your
             brute force on hundreds of random inputs, and stays under the
             time limit on big inputs
    notes    notes.md has every section filled in
    rust / java / cpp
             the translation passes the hand-written cases and matches your
             Python answers on the same random and big inputs, within the
             time limit (C++ correctness runs under AddressSanitizer)
    lc       you marked it accepted on LeetCode (`neet lc`)
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import re
from dataclasses import dataclass, field
from types import ModuleType
from typing import Optional

from . import runners
from .runners import STUB_MARK, solution_file
from .spec import LANG_LABEL, ROOT, Problem
from . import stubs
from .stubs import NOTES_SECTIONS
from .wiretypes import normalize

STAGES = ("brute", "optimal", "notes", "java", "rust", "cpp", "lc")
STAGE_LABEL = {"brute": "Brute", "optimal": "Optimal", "notes": "Notes", "rust": "Rust",
               "java": "Java", "cpp": "C++", "lc": "LeetCode"}
TRANSLATIONS = ("java", "rust", "cpp")  # Java first: it may be the interview language


@dataclass
class Tier:
    name: str
    passed: bool
    detail: str = ""


@dataclass
class StageResult:
    stage: str
    status: str            # pass | fail | todo (still a stub) | locked | skip
    tiers: list[Tier] = field(default_factory=list)
    note: str = ""


# ------------------------------------------------------------ problem data

def _load_module(prob: Problem, name: str) -> Optional[ModuleType]:
    path = prob.dir / f"{name}.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"neet_{name}_{prob.lc}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def hand_cases(prob: Problem) -> tuple[list, list]:
    spec = prob.spec
    inputs, expected = [], []
    for c in prob.cases():
        if spec.kind == "function":
            inp = {p.name: normalize(p.ty, c["in"][p.name]) for p in spec.method.params}
            types = spec.emit_types()
            out = c["out"]
            exp = normalize(types[0], out) if len(types) == 1 else [normalize(t, v) for t, v in zip(types, out)]
        elif spec.kind == "design":
            inp = {"ops": c["ops"], "args": c["args"]}
            by_name = {m.name: m for m in spec.methods}
            exp = [None] + [None if v is None else normalize(by_name[op].returns, v)
                            for op, v in zip(c["ops"][1:], c["out"][1:])]
        else:
            inp = {p.name: normalize(p.ty, c["in"][p.name]) for p in spec.encode.params}
            exp = inp[spec.encode.params[0].name]
        inputs.append(inp)
        expected.append(exp)
    return inputs, expected


def random_inputs(prob: Problem, size: str, n: int, seed: int) -> list:
    gen = _load_module(prob, "gen")
    if gen is None or n <= 0:
        return []
    rng = random.Random(f"{seed}-{size}")
    return [gen.gen(rng, size) for _ in range(n)]


# ------------------------------------------------------------ comparison

def _key(x) -> str:
    return json.dumps(x, sort_keys=True)


def _close(a, b, tol: float) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or isinstance(a, bool):
            return False
        return math.isclose(a, b, rel_tol=tol, abs_tol=tol)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b))
    return a == b


def compare(prob: Problem, inp, got, exp, checker: Optional[ModuleType]) -> Optional[str]:
    """None if `got` is acceptable, otherwise a short reason."""
    spec = prob.spec
    mode = spec.compare
    if spec.kind == "codec":
        return None if got == exp else "decode(encode(x)) did not give back x"
    if mode == "custom":
        r = checker.check(inp, got, exp)
        if r is True or r is None:
            return None
        return r if isinstance(r, str) else "wrong answer"
    if exp is None:  # no answer key for this case (big inputs without an oracle)
        return None
    if mode == "unordered" and isinstance(got, list) and isinstance(exp, list):
        ok = sorted(map(_key, got)) == sorted(map(_key, exp))
    elif mode == "unordered_deep" and isinstance(got, list) and isinstance(exp, list):
        def deep(v):
            return sorted(_key(sorted(map(_key, x)) if isinstance(x, list) else x) for x in v)
        ok = deep(got) == deep(exp)
    elif mode == "float" or spec.kind == "design":
        ok = _close(got, exp, spec.tol)
    else:
        ok = got == exp
    return None if ok else "wrong answer"


def _show(v, limit: int = 400) -> str:
    s = json.dumps(v)
    return s if len(s) <= limit else s[:limit] + f"... ({len(s)} chars)"


def _failure(inp, got, exp, why: str) -> str:
    lines = [f"{why}", f"  input:    {_show(inp)}"]
    if exp is not None:
        lines.append(f"  expected: {_show(exp)}")
    lines.append(f"  got:      {_show(got)}")
    return "\n".join(lines)


def check_outputs(prob: Problem, inputs, outs, expected, checker, name: str) -> Tier:
    fails = []
    for inp, got, exp in zip(inputs, outs, expected):
        why = compare(prob, inp, got, exp, checker)
        if why:
            fails.append((len(_key(inp)), inp, got, exp, why))
    if not fails:
        return Tier(name, True, f"{len(inputs)}/{len(inputs)}")
    fails.sort(key=lambda f: f[0])  # show the smallest failing input
    _, inp, got, exp, why = fails[0]
    return Tier(name, False, f"{len(inputs) - len(fails)}/{len(inputs)} passed. Smallest failure:\n"
                + _failure(inp, got, exp, why))


def _run_problem(res: runners.RunResult, inputs, name: str) -> Optional[Tier]:
    """A Tier describing a compile error, crash or timeout, or None if the run finished."""
    if res.ok:
        return None
    if res.status == "compile":
        return Tier(name, False, "Compile error:\n" + _tail(_clean(res.detail), 60))
    idx = len(res.outs)
    where = f"\n  on input: {_show(inputs[idx])}" if idx < len(inputs) else ""
    if res.status == "timeout":
        return Tier(name, False, f"Timed out (infinite loop, or far too slow).{where}")
    return Tier(name, False, f"Crashed.{where}\n" + _crash_summary(_clean(res.detail)))


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text)


def is_stub(prob: Problem, lang: str, role: str = "solution") -> bool:
    """Not started = missing, or still exactly the generated stub (whitespace aside).

    Once you've edited the file it gets graded, even if a placeholder line is
    still in it; hitting that line at runtime is reported as a failure that
    points at it (see _placeholder_hint)."""
    path = solution_file(prob, lang, role)
    if not path.exists():
        return True
    pristine = {
        "python": lambda: stubs.python_stub(prob, role),
        "rust": lambda: stubs.rust_stub(prob),
        "java": lambda: stubs.java_stub(prob),
        "cpp": lambda: stubs.cpp_stub(prob),
    }[lang]()
    return _squash(path.read_text()) == _squash(pristine)


def _placeholder_hint(prob: Problem, lang: str, role: str = "solution") -> str:
    """Name the leftover placeholder lines, if any, so a crash on one is obvious."""
    path = solution_file(prob, lang, role)
    if not path.exists():
        return ""
    hits = [i for i, l in enumerate(path.read_text().splitlines(), 1) if STUB_MARK in l]
    if not hits:
        return ""
    where = ", ".join(str(i) for i in hits)
    return (f"\nNote: {path.relative_to(prob.dir)} still has the placeholder "
            f"(\"{STUB_MARK}\") on line {where}. If your code reaches it, it throws. "
            "Delete it once that method is really written.")


def _with_hint(r: "StageResult", prob: Problem, lang: str, roles: tuple[str, ...]) -> "StageResult":
    """On failure, point at any leftover placeholder lines in the files involved."""
    if r.status == "fail" and r.tiers:
        bad = next((t for t in reversed(r.tiers) if not t.passed), None)
        # the brute force only matters when it's the one that broke
        roles = tuple(x for x in roles if x != "brute" or (bad and "BRUTE" in bad.detail) or len(roles) == 1)
        hint = "".join(_placeholder_hint(prob, lang, role) for role in roles)
        if hint and bad:
            bad.detail += hint
    return r


def _clean(text: str) -> str:
    text = text.replace(str(ROOT) + "/", "")
    return "\n".join(l for l in text.splitlines() if not l.startswith("Picked up "))


def _crash_summary(text: str) -> str:
    """The useful part of a crash report, which is not always the end of it."""
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if "ERROR: AddressSanitizer" in l:   # what went wrong + the first frames (your code)
            summary = [x for x in lines if x.startswith("SUMMARY:")]
            return "\n".join(lines[i:i + 8] + summary)
    ub = [l for l in lines if "runtime error:" in l]
    if ub:
        return "\n".join(ub[:5])
    for i, l in enumerate(lines):
        if re.match(r"(Exception in thread|java\.|[\w.]+(Exception|Error)\b)", l):
            frames = [x for x in lines[i + 1:] if x.strip().startswith("at ")][:6]
            return "\n".join([l] + frames)
    return _tail(text, 25)


def _tail(text: str, n: int) -> str:
    lines = text.rstrip().splitlines()
    return "\n".join(lines[-n:])


# ------------------------------------------------------------ the stages

def _hand_tier(prob, lang, role, inputs, expected, checker, optimized) -> Tier:
    res = runners.run(prob, lang, inputs, timeout=60, role=role, optimized=optimized)
    return _run_problem(res, inputs, "examples") or check_outputs(prob, inputs, res.outs, expected, checker, "examples")


def _perf_tier(prob, lang, inputs, expected, checker, limit) -> tuple[Tier, list]:
    res = runners.run(prob, lang, inputs, timeout=limit * len(inputs) * 1.5 + 5)
    bad = _run_problem(res, inputs, "speed")
    if bad:
        if res.status == "timeout":
            bad.detail = f"Over the time limit ({limit:g}s per big input). Is your complexity right?"
        return bad, []
    worst = max(res.ns) / 1e9 if res.ns else 0.0
    if worst > limit:
        return Tier("speed", False, f"slowest big input took {worst:.2f}s; the limit is {limit:g}s. "
                    "Is your complexity right?"), res.outs
    t = check_outputs(prob, inputs, res.outs, expected, checker, "speed")
    if t.passed:
        t.detail = f"{len(inputs)} big inputs, slowest {worst * 1000:.0f} ms (limit {limit:g}s)"
    return t, res.outs


def _forbidden(prob: Problem, lang: str) -> Optional[str]:
    path = solution_file(prob, lang)
    text = path.read_text()
    if lang == "python":
        text = re.sub(r"#.*", "", text)
    else:
        text = re.sub(r"//.*|/\*.*?\*/", "", text, flags=re.S)
    text = text.replace(runners.STUB_MARK, "")
    for bad in prob.spec.forbid.get(lang, []):
        # Word boundaries, so banning HashMap doesn't trip on a class named MyHashMap.
        pat = (r"\b" if bad[0].isalnum() else "") + re.escape(bad) + (r"\b" if bad[-1].isalnum() else "")
        if re.search(pat, text):
            return bad
    return None


def grade_brute(prob: Problem) -> StageResult:
    if not prob.spec.brute:
        return StageResult("brute", "skip", note="no brute force stage for this problem")
    if is_stub(prob, "python", "brute"):
        return StageResult("brute", "todo", note="python/brute.py is still a stub")
    checker = _load_module(prob, "check")
    inputs, expected = hand_cases(prob)
    t = _hand_tier(prob, "python", "brute", inputs, expected, checker, True)
    return _with_hint(StageResult("brute", "pass" if t.passed else "fail", [t]), prob, "python", ("brute",))


class Oracle:
    """Random inputs and your Python answers to them, shared by the translations."""

    def __init__(self, prob: Problem, seed: int):
        self.prob, self.seed = prob, seed
        spec = prob.spec
        self.small = random_inputs(prob, "small", spec.small, seed)
        self.large = random_inputs(prob, "large", spec.large, seed)
        self.small_exp: Optional[list] = None
        self.large_exp: Optional[list] = None
        self.failed: Optional[str] = None  # set when your Python can't serve as the answer key

    def identity(self, inputs) -> list:
        name = self.prob.spec.encode.params[0].name
        return [i[name] for i in inputs]


def grade_optimal(prob: Problem, oracle: Oracle) -> StageResult:
    r = _with_hint(_grade_optimal(prob, oracle), prob, "python", ("solution", "brute"))
    if r.status != "pass":
        oracle.failed = "Your Python optimal solution isn't passing right now, so it can't be the answer key."
    return r


def _grade_optimal(prob: Problem, oracle: Oracle) -> StageResult:
    spec = prob.spec
    if is_stub(prob, "python"):
        return StageResult("optimal", "todo", note="python/solution.py is still a stub")
    bad = _forbidden(prob, "python")
    if bad:
        return StageResult("optimal", "fail", [Tier("rules", False, f"`{bad}` is off limits for the optimal "
                                                    "solution here (see README). Build it yourself!")])
    checker = _load_module(prob, "check")
    tiers = []
    inputs, expected = hand_cases(prob)
    tiers.append(_hand_tier(prob, "python", "solution", inputs, expected, checker, True))
    if not tiers[-1].passed:
        return StageResult("optimal", "fail", tiers)

    # Stress: your optimal against your brute force on many random inputs.
    if oracle.small:
        if spec.kind == "codec":
            exp_small = oracle.identity(oracle.small)
        elif spec.brute:
            if is_stub(prob, "python", "brute"):
                return StageResult("optimal", "fail", tiers + [Tier(
                    "random", False, "Write the brute force first: it's the answer key for the random tests.")])
            b = runners.run(prob, "python", oracle.small, timeout=120, role="brute")
            bad_tier = _run_problem(b, oracle.small, "random")
            if bad_tier:
                bad_tier.detail = "Your BRUTE FORCE failed on a random input, so it can't be the answer key.\n" \
                                  + bad_tier.detail
                return StageResult("optimal", "fail", tiers + [bad_tier])
            exp_small = b.outs
        else:
            exp_small = [None] * len(oracle.small)
        res = runners.run(prob, "python", oracle.small, timeout=120)
        t = _run_problem(res, oracle.small, "random") or check_outputs(
            prob, oracle.small, res.outs, exp_small, checker, "random")
        oracle.small_exp = res.outs
        if t.passed and spec.brute and spec.kind != "codec":
            t.detail += " agree with your brute force"
        tiers.append(t)
        if not t.passed:
            return StageResult("optimal", "fail", tiers)

    # Speed: big inputs under the time limit.
    if oracle.large:
        exp_large = oracle.identity(oracle.large) if spec.kind == "codec" else [None] * len(oracle.large)
        t, outs = _perf_tier(prob, "python", oracle.large, exp_large, checker, spec.limit_py)
        oracle.large_exp = outs
        tiers.append(t)
        if not t.passed:
            return StageResult("optimal", "fail", tiers)
    return StageResult("optimal", "pass", tiers)


def grade_notes(prob: Problem, unlocked: bool = True) -> StageResult:
    path = prob.dir / "notes.md"
    if not unlocked:
        return StageResult("notes", "locked", note="pass Optimal first: notes explain a solution you've proven")
    if not path.exists():
        return StageResult("notes", "todo", note="notes.md is missing (run `neet sync`)")
    text = re.sub(r"<!--.*?-->", "", path.read_text(), flags=re.S)
    sections = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        sections[title.strip().lower()] = body.strip()
    missing = []
    for name in NOTES_SECTIONS:
        body = sections.get(name.lower(), "")
        if name == "Complexity":
            vals = dict(re.findall(r"-\s*(Time|Space):\s*(.*)", body))
            if not vals.get("Time", "").strip() or not vals.get("Space", "").strip():
                missing.append("Complexity (both Time and Space)")
        elif not body:
            missing.append(name)
    if missing and len(missing) == len(NOTES_SECTIONS):
        return StageResult("notes", "todo", note="notes.md is still empty")
    if missing:
        return StageResult("notes", "fail", [Tier("sections", False, "Still empty: " + ", ".join(missing))])
    return StageResult("notes", "pass", [Tier("sections", True, "all sections filled in")])


def _python_answers(prob: Problem, oracle: Oracle) -> Optional[str]:
    """Fill the oracle with your Python answers. Returns an error message on failure."""
    spec = prob.spec
    if oracle.failed:
        return oracle.failed
    if oracle.small_exp is not None and oracle.large_exp is not None:
        return None
    if spec.kind == "codec":
        oracle.small_exp, oracle.large_exp = oracle.identity(oracle.small), oracle.identity(oracle.large)
        return None
    s = runners.run(prob, "python", oracle.small, timeout=120)
    lg = runners.run(prob, "python", oracle.large, timeout=spec.limit_py * len(oracle.large) * 1.5 + 5)
    if not s.ok or not lg.ok:
        oracle.failed = "Your Python optimal solution failed on this run's random inputs; fix it first."
        return oracle.failed
    oracle.small_exp, oracle.large_exp = s.outs, lg.outs
    return None


def grade_translation(prob: Problem, lang: str, oracle: Oracle, unlocked: bool) -> StageResult:
    return _with_hint(_grade_translation(prob, lang, oracle, unlocked), prob, lang, ("solution",))


def _grade_translation(prob: Problem, lang: str, oracle: Oracle, unlocked: bool) -> StageResult:
    spec = prob.spec
    if lang in spec.skip:
        return StageResult(lang, "skip", note=f"LeetCode doesn't offer this problem in {LANG_LABEL[lang]}")
    if is_stub(prob, lang):
        return StageResult(lang, "todo", note=f"{LANG_LABEL[lang]} solution is still a stub")
    if not unlocked:
        return StageResult(lang, "locked", note="pass Optimal and Notes first, then translate")
    bad = _forbidden(prob, lang)
    if bad:
        return StageResult(lang, "fail", [Tier("rules", False, f"`{bad}` is off limits here (see README).")])
    err = _python_answers(prob, oracle)
    if err:
        return StageResult(lang, "fail", [Tier("answer key", False, err)])
    checker = _load_module(prob, "check")
    tiers = []
    inputs, expected = hand_cases(prob)
    sanitized = lang != "cpp"  # C++ correctness tiers run the AddressSanitizer build
    tiers.append(_hand_tier(prob, lang, "solution", inputs, expected, checker, sanitized))
    if not tiers[-1].passed:
        return StageResult(lang, "fail", tiers)
    if oracle.small:
        res = runners.run(prob, lang, oracle.small, timeout=120, optimized=sanitized)
        t = _run_problem(res, oracle.small, "random") or check_outputs(
            prob, oracle.small, res.outs, oracle.small_exp, checker, "random")
        if t.passed:
            t.detail += " match your Python"
        tiers.append(t)
        if not t.passed:
            return StageResult(lang, "fail", tiers)
    if oracle.large:
        t, _ = _perf_tier(prob, lang, oracle.large, oracle.large_exp, checker, spec.limit_native)
        tiers.append(t)
        if not t.passed:
            return StageResult(lang, "fail", tiers)
    return StageResult(lang, "pass", tiers)
