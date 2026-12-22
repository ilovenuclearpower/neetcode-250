"""Loading the catalog and per-problem specs.

Each ready problem has a spec.toml. Three kinds exist:

function  one method on class Solution (most problems)
    method = "twoSum"
    params = [{ name = "nums", type = "int[]" }, { name = "target", type = "int" }]
    returns = "int[]"
    emit = ["return"]        # optional; list param names to also check in-place edits

design    a class you build, driven by a sequence of calls (LRU Cache, ...)
    class = "MyHashMap"
    ctor = []                # constructor params
    [[methods]]
    name = "put"
    params = [...]
    returns = "void"
    mutates = true           # optional; default: void methods mutate, others don't

codec     encode/decode pair checked by round trip (Encode and Decode Strings, ...)
    class = "Codec"
    encode = { name = "encode", params = [...], returns = "string" }
    decode = { name = "decode", params = [...], returns = "List<string>" }

Common optional keys:
    compare = "exact" | "unordered" | "unordered_deep" | "float" | "custom"
    brute = true             # false when there is no meaningful brute force
    small = 300              # random cases checked against the oracle
    large = 4                # big random cases that enforce the time limit
    limit_py = 2.0           # seconds allowed per large case in Python
    limit_native = 1.0       # ... in Rust, Java and C++
    hints = ["...", "..."]
    [forbid]                 # substrings not allowed in the optimal solution
    python = ["sorted(", ".sort("]
"""
from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .wiretypes import Ty, parse

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = ROOT / "problems"
LANGS = ("python", "java", "rust", "cpp")
LANG_LABEL = {"python": "Python", "rust": "Rust", "java": "Java", "cpp": "C++"}


@dataclass
class Param:
    name: str
    ty: Ty
    mut: bool = False


@dataclass
class Method:
    name: str
    params: list[Param]
    returns: Ty
    mutates: Optional[bool] = None  # design methods: does it change the object? (Rust &mut self)


@dataclass
class Spec:
    kind: str
    method: Optional[Method] = None          # function
    cls: str = "Solution"                    # design / codec
    ctor: list[Param] = field(default_factory=list)
    methods: list[Method] = field(default_factory=list)
    encode: Optional[Method] = None
    decode: Optional[Method] = None
    emit: list[str] = field(default_factory=lambda: ["return"])
    compare: str = "exact"
    tol: float = 1e-5
    brute: bool = True
    small: int = 300
    large: int = 4
    limit_py: float = 2.0
    limit_native: float = 1.0
    hints: list[str] = field(default_factory=list)
    forbid: dict = field(default_factory=dict)
    skip: list[str] = field(default_factory=list)  # translations LeetCode doesn't offer, e.g. ["rust"]

    def emit_types(self) -> list[Ty]:
        """Types of the values a function-kind driver writes back."""
        by_name = {p.name: p.ty for p in self.method.params}
        return [self.method.returns if e == "return" else by_name[e] for e in self.emit]


def _params(raw) -> list[Param]:
    return [Param(p["name"], parse(p["type"]), bool(p.get("mut", False))) for p in raw]


def _method(raw) -> Method:
    return Method(raw["name"], _params(raw.get("params", [])), parse(raw.get("returns", "void")), raw.get("mutates"))


def load_spec(path: Path) -> Spec:
    raw = tomllib.loads(path.read_text())
    kind = raw.get("kind", "function")
    s = Spec(kind=kind)
    if kind == "function":
        s.method = _method({"name": raw["method"], "params": raw.get("params", []), "returns": raw["returns"]})
        s.emit = raw.get("emit", ["return"])
    elif kind == "design":
        s.cls = raw["class"]
        s.ctor = _params(raw.get("ctor", []))
        s.methods = [_method(m) for m in raw["methods"]]
    elif kind == "codec":
        s.cls = raw.get("class", "Codec")
        s.encode = _method(raw["encode"])
        s.decode = _method(raw["decode"])
    else:
        raise ValueError(f"{path}: unknown kind {kind}")
    for key in ("compare", "tol", "brute", "small", "large", "limit_py", "limit_native", "hints", "forbid", "skip"):
        if key in raw:
            setattr(s, key, raw[key])
    return s


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("&", "and")).strip("-")


@dataclass
class Problem:
    lc: int
    title: str
    slug: str
    difficulty: str
    zone: str
    zone_index: int
    premium: bool
    order: int  # position on the map
    custom: bool = False  # a Specials problem: not on LeetCode
    solo: bool = False    # "no hands": hints are locked, No Hands bonus for solving it cold

    @property
    def dir(self) -> Path:
        return PROBLEMS / f"{self.zone_index + 1:02d}-{slugify(self.zone)}" / f"{self.lc:04d}-{self.slug}"

    @property
    def ready(self) -> bool:
        return (self.dir / "spec.toml").exists()

    @property
    def url(self) -> Optional[str]:
        return None if self.custom else f"https://leetcode.com/problems/{self.slug}/"

    @property
    def neetcode_url(self) -> Optional[str]:
        return None if self.custom else f"https://neetcode.io/problems/{self.slug}"

    _spec: Optional[Spec] = field(default=None, repr=False, compare=False)

    @property
    def spec(self) -> Spec:
        if self._spec is None:
            self._spec = load_spec(self.dir / "spec.toml")
        return self._spec

    def cases(self) -> list[dict]:
        p = self.dir / "cases.json"
        return json.loads(p.read_text()) if p.exists() else []

    @property
    def rust_crate(self) -> str:
        return f"p{self.lc:04d}-{self.slug}"


class Catalog:
    def __init__(self) -> None:
        raw = json.loads((ROOT / "catalog.json").read_text())
        self.zones: list[str] = raw["zones"]
        self.problems: list[Problem] = []
        for i, p in enumerate(raw["problems"]):
            self.problems.append(Problem(
                lc=p["lc"], title=p["title"], slug=p["slug"], difficulty=p["difficulty"],
                zone=p["zone"], zone_index=self.zones.index(p["zone"]), premium=p["premium"], order=i,
                custom=p.get("custom", False), solo=p.get("solo", False)))
        self.by_lc = {p.lc: p for p in self.problems}

    def zone_problems(self, zone: str) -> list[Problem]:
        return [p for p in self.problems if p.zone == zone]

    def find(self, key: str) -> Problem:
        """Look a problem up by LeetCode number, slug, or a unique piece of its title."""
        key = key.strip().lower()
        if key.isdigit() and int(key) in self.by_lc:
            return self.by_lc[int(key)]
        hits = [p for p in self.problems if key == p.slug or key in p.title.lower() or key in p.slug]
        if len(hits) == 1:
            return hits[0]
        if not hits:
            raise SystemExit(f"No problem matches {key!r}.")
        names = ", ".join(f"{p.lc} {p.title}" for p in hits[:8])
        raise SystemExit(f"{key!r} matches several problems: {names}")
