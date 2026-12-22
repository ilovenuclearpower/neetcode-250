"""Machine-readable output for editor plugins (`neet list --json`, `neet show --json`).

Every --json command prints exactly one JSON object on stdout:
    {"ok": true,  "data": ...}
    {"ok": false, "error": "human readable message"}
Paths are absolute. Nothing else is written to stdout.
"""
from __future__ import annotations

import json
import sys

from datetime import datetime

from .game import PAR_MINUTES, LANG_STAGE, Progress, level_for, now
from .grade import STAGES
from .runners import solution_file
from .spec import LANG_LABEL, Problem

API_VERSION = 1


def emit(data=None, error: str | None = None) -> None:
    out = {"ok": error is None, "api": API_VERSION}
    if error is None:
        out["data"] = data
    else:
        out["error"] = error
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")


def problem_summary(prog: Progress, p: Problem) -> dict:
    done, total = prog.done_count(p)
    return {
        "lc": p.lc, "title": p.title, "slug": p.slug, "difficulty": p.difficulty,
        "zone": p.zone, "ready": p.ready, "custom": p.custom, "solo": p.solo, "premium": p.premium,
        "dir": str(p.dir), "stages": {s: prog.has(p, s) for s in STAGES},
        "skip": list(p.spec.skip) if p.ready else [],
        "done": done, "total": total, "complete": prog.complete(p),
    }


def files(p: Problem) -> dict:
    f = {"brute": solution_file(p, "python", "brute")}
    for lang in LANG_STAGE:
        f[lang] = solution_file(p, lang)
    f["notes"] = p.dir / "notes.md"
    f["readme"] = p.dir / "README.md"
    return {k: str(v) for k, v in f.items() if v.exists()}


def player(prog: Progress) -> dict:
    level, have, need = level_for(prog.xp)
    nxt = prog.next_problem()
    timer = prog.d.get("timer")
    if timer:
        timer = dict(timer, elapsed_min=round((now() - datetime.fromisoformat(timer["start"])).total_seconds() / 60, 1))
    return {"xp": prog.xp, "level": level, "level_xp": have, "level_need": need,
            "week_xp": prog.week_xp(), "weekly_goal": prog.d.get("weekly_goal", 400),
            "current": prog.d.get("current"), "next": nxt.lc if nxt else None,
            "timer": timer}


def list_all(prog: Progress) -> dict:
    return {"player": player(prog), "zones": prog.cat.zones,
            "problems": [problem_summary(prog, p) for p in prog.cat.problems]}


def show(prog: Progress, p: Problem) -> dict:
    d = problem_summary(prog, p)
    d["url"], d["neetcode_url"] = p.url, p.neetcode_url
    d["par_minutes"] = PAR_MINUTES[p.difficulty]
    d["hints_used"] = prog.d["hints"].get(str(p.lc), 0)
    d["hints_total"] = len(p.spec.hints) if p.ready else 0
    d["files"] = files(p) if p.ready else {}
    d["languages"] = {k: LANG_LABEL[k] for k in LANG_STAGE}
    d["player"] = player(prog)
    return d
