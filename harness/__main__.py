"""neet: the NeetCode 250 practice harness.

    neet                     the dashboard (grid, levels, next quest)
    neet next                pick up your next quest
    neet show [problem]      the problem card: summary, examples, your progress
    neet start [problem]     start the speedrun timer
    neet run [problem] [which] [--case 1,3] [--input JSON] [--random N]
                             run your code on the examples and SHOW what it prints;
                             which: brute python java rust cpp (default: what you're on)
    neet grade [problem] [stage ...]
                             run the tests; stages: brute optimal notes java rust cpp
    neet hint [problem]      reveal the next hint (cancels the speedrun bonus)
    neet lc [problem]        mark it accepted on LeetCode (honor system)
    neet zone [zone]         every problem in a zone with its quest row
    neet badges              badges earned and still to get
    neet log                 recent XP
    neet goal <xp>           set your weekly XP goal
    neet sync                create any missing stub files
    neet docs <lang> <name>  offline docs: java Deque.pollFirst, python heapq,
                             rust VecDeque::pop_front, cpp vector::push_back

A problem can be a LeetCode number (1), a slug (two-sum) or part of a title
("anagram"). Leave it out to mean the problem you're on.
"""
from __future__ import annotations

import argparse
import random
import sys

from rich.text import Text

from . import dashboard as ui
from .game import PAR_MINUTES, Progress, stamp
from .grade import (STAGES, TRANSLATIONS, Oracle, grade_brute, grade_notes, grade_optimal,
                    grade_translation)
from .spec import ROOT, Problem
from .stubs import sync_all, sync_problem

console = ui.console


def resolve(prog: Progress, key: str | None, need_ready: bool = True) -> Problem:
    if key:
        p = prog.cat.find(key)
    else:
        p = prog.next_problem()
        if p is None:
            raise SystemExit("Nothing left to do in the ready zones. Ask Claude to build the next one!")
    if need_ready and not p.ready:
        raise SystemExit(f"{p.lc}. {p.title} isn't built yet (it's in {p.zone}).")
    return p


def cmd_list(prog: Progress, a) -> None:
    for p in prog.cat.problems:
        d, n = prog.done_count(p)
        mark = "✓" if prog.complete(p) else (f"{d}/{n}" if p.ready else "·")
        console.print(f"{p.lc:>5}  {mark:>4}  {p.difficulty:<6}  {p.zone:<22} {p.title}")


def cmd_docs(prog: Progress, a) -> None:
    from rich.markdown import Markdown
    from .docs import DocsError, lookup
    try:
        r = lookup(a.lang, " ".join(a.query), full=a.full)
    except DocsError as e:
        raise SystemExit(str(e))
    console.print(Markdown(r["text"]))
    if r["also"]:
        console.print(Text("Also: " + ", ".join(r["also"]), style="dim"))
    console.print(Text(f"Source: {r['source']}", style="dim"))


def cmd_dashboard(prog: Progress, a) -> None:
    ui.show_dashboard(prog)


def cmd_next(prog: Progress, a) -> None:
    p = prog.next_problem()
    if p is None:
        console.print("Every ready problem is complete. Time for a new zone!")
        return
    prog.d["current"] = p.lc
    prog.save()
    ui.show_problem(prog, p)


def cmd_show(prog: Progress, a) -> None:
    p = resolve(prog, a.problem, need_ready=False)
    ui.show_problem(prog, p)


def cmd_start(prog: Progress, a) -> None:
    p = resolve(prog, a.problem)
    sync_problem(p)
    prog.d["current"] = p.lc
    prog.d["timer"] = {"lc": p.lc, "start": stamp()}
    prog.save()
    ui.show_problem(prog, p)
    console.print(Text(f"⏱  Timer started. Pass Optimal within {PAR_MINUTES[p.difficulty]} min "
                       "with no hints for the speedrun bonus.", style="bold #ffcc33"))


def cmd_hint(prog: Progress, a) -> None:
    p = resolve(prog, a.problem)
    hints = p.spec.hints
    used = prog.d["hints"].get(str(p.lc), 0)
    if not hints:
        console.print("No hints written for this one. Try describing the brute force out loud first.")
        return
    if p.solo and not used and not a.give_up:
        console.print(Text("🙌 Solo problem: no hands. ", style="bold #ff2a6d") + Text(
            "Solve it cold for the No Hands bonus. Talk the brute force through out loud, "
            "then use `neet run` and print statements, not hints. "
            f"If you're truly stuck: `neet hint {p.lc} --give-up` (forfeits No Hands)."))
        return
    if used >= len(hints):
        console.print(Text("That was the last hint. Here they all are again:", style="dim"))
        n = len(hints)
    else:
        n = used + 1
        prog.d["hints"][str(p.lc)] = n
        prog.save()
    for i, h in enumerate(hints[:n], 1):
        console.print(Text(f"Hint {i}/{len(hints)}: ", style="bold #ffcc33") + Text(h))


RUN_TARGETS = {"brute": ("python", "brute"), "python": ("python", "solution"), "optimal": ("python", "solution"),
               "py": ("python", "solution"), "java": ("java", "solution"), "rust": ("rust", "solution"),
               "cpp": ("cpp", "solution"), "c++": ("cpp", "solution")}


def cmd_run(prog: Progress, a) -> None:
    """Run one solution on the examples (or your own input) and show everything it prints."""
    import json as _json

    from . import runners
    from .grade import _clean, _crash_summary, _load_module, compare, hand_cases, random_inputs

    p = resolve(prog, a.problem)
    sync_problem(p)
    if a.which:
        if a.which not in RUN_TARGETS:
            raise SystemExit(f"Unknown target {a.which!r}. Use one of: brute python java rust cpp")
        lang, role = RUN_TARGETS[a.which]
    else:  # whatever you're working on right now
        step = prog.next_step(p) or "optimal"
        lang, role = {"brute": ("python", "brute"), "optimal": ("python", "solution"), "notes": ("python", "solution"),
                      "java": ("java", "solution"), "rust": ("rust", "solution"), "cpp": ("cpp", "solution")}[step]
        if role == "brute" and not p.spec.brute:
            role = "solution"
    if lang in p.spec.skip:
        raise SystemExit(f"{p.lc}. {p.title} has no {lang} stage (LeetCode doesn't offer it in {lang}).")

    inputs, expected = hand_cases(p)
    labels = [f"example {i + 1}" for i in range(len(inputs))]
    if a.input:
        inputs, expected, labels = [_json.loads(a.input)], [None], ["your input"]
    elif a.random:
        inputs = random_inputs(p, "small", a.random, random.randrange(1_000_000))
        expected, labels = [None] * len(inputs), [f"random {i + 1}" for i in range(len(inputs))]
    elif a.case:
        picks = [int(x) - 1 for x in a.case.split(",")]
        bad = [i + 1 for i in picks if not 0 <= i < len(inputs)]
        if bad:
            raise SystemExit(f"There are {len(inputs)} examples; no example {bad[0]}.")
        inputs, expected, labels = [inputs[i] for i in picks], [expected[i] for i in picks], [labels[i] for i in picks]

    who = f"{role}.py" if lang == "python" else lang
    console.print(Text(f"Running {who} for {p.lc}. {p.title} on {len(inputs)} input(s)", style="bold"))
    with console.status("compiling…" if lang != "python" else "running…"):
        res = runners.run(p, lang, inputs, timeout=60, role=role, optimized=False)
    if res.status == "compile":
        console.print(Text("Compile error:", style="bold #ff5f5f"))
        console.print(_clean(res.detail))
        return
    checker = _load_module(p, "check")
    for i, (label, inp) in enumerate(zip(labels, inputs)):
        console.print(Text(f"\n── {label} ", style="bold #82aaff") + Text(ui_short(inp), style="dim"))
        log = res.logs[i] if i < len(res.logs) else res.tail_log
        if log:
            console.print(Text(log))
        if i >= len(res.outs):
            what = "timed out" if res.status == "timeout" else "crashed"
            console.print(Text(f"✗ {what}", style="bold #ff5f5f"))
            if res.status != "timeout":
                console.print(Text(_crash_summary(_clean(res.detail)), style="#e5c07b"))
            break
        got, exp = res.outs[i], expected[i]
        line = Text("→ ", style="bold") + Text(ui_short(got), style="bold")
        if exp is not None or p.spec.compare == "custom":
            why = compare(p, inp, got, exp, checker)
            line += Text("   ✓" if not why else f"   ✗ {why}; expected {ui_short(exp)}",
                         style=ui.DONE if not why else "#ff5f5f")
        console.print(line)
    if res.ok and res.stderr.strip():
        console.print(Text("\nstderr:", style="dim"))
        console.print(Text(_clean(res.stderr), style="dim"))
    console.print(Text("\n(neet run never changes your progress. `neet grade` is the real test.)", style="dim"))


def ui_short(v, limit: int = 160) -> str:
    import json as _json
    s = _json.dumps(v)
    return s if len(s) <= limit else s[:limit] + "…"


def cmd_lc(prog: Progress, a) -> None:
    p = resolve(prog, a.problem)
    if p.custom:
        raise SystemExit("Specials aren't on LeetCode, so there's nothing to verify there.")
    if not prog.has(p, "optimal"):
        raise SystemExit("Pass your own Optimal tests first, then submit on LeetCode.")
    _apply(prog, p, ["lc"], animate=not a.no_animation)


def cmd_zone(prog: Progress, a) -> None:
    if a.zone:
        key = a.zone.lower()
        zones = [z for z in prog.cat.zones if key in z.lower()]
        if not zones:
            raise SystemExit(f"No zone matches {a.zone!r}. Zones: {', '.join(prog.cat.zones)}")
        zone = zones[0]
    else:
        p = prog.next_problem()
        zone = p.zone if p else prog.cat.zones[0]
    ui.show_zone(prog, zone)


def cmd_badges(prog: Progress, a) -> None:
    ui.show_badges(prog)


def cmd_log(prog: Progress, a) -> None:
    for e in prog.d["events"][-a.n:]:
        console.print(Text(f"{e['at'][:16].replace('T', ' ')}  ", style="dim") +
                      Text(f"+{e['xp']:<4}", style="bold #c3e88d") + Text(e["what"]))


def cmd_goal(prog: Progress, a) -> None:
    prog.d["weekly_goal"] = max(1, a.xp)
    prog.save()
    console.print(f"Weekly goal set to {a.xp} XP.")


def cmd_sync(prog: Progress, a) -> None:
    created = sync_all()
    for c in created:
        console.print(f"created {c.relative_to(ROOT)}")
    console.print(f"{len(created)} files created.")


def _apply(prog: Progress, p: Problem, new_stages: list[str], animate: bool) -> None:
    """Record newly passed stages and celebrate them."""
    new_stages = [s for s in new_stages if not prog.has(p, s)]
    if not new_stages:
        return
    xp_before = prog.xp
    zone_before = ui.zone_fraction(prog, p.zone)
    events = []
    for s in new_stages:
        events += prog.record(p, s)
    badges = prog.check_badges()
    prog.save()
    ui.celebrate(prog, p, new_stages, events, xp_before, zone_before, badges, animate)


def cmd_grade(prog: Progress, a) -> None:
    p = resolve(prog, a.problem)
    sync_problem(p)
    prog.d["current"] = p.lc
    wanted = a.stages or [s for s in STAGES if s != "lc"]
    bad = [s for s in wanted if s not in STAGES or s == "lc"]
    if bad:
        raise SystemExit(f"Unknown stage {bad[0]!r}. Stages: brute optimal notes rust java cpp")
    seed = a.seed if a.seed is not None else random.randrange(1_000_000)
    oracle = Oracle(p, seed)
    console.print(Text(f"Grading {p.lc}. {p.title}", style="bold") + Text(f"   seed {seed}", style="dim"))

    results = []
    passed = []
    with console.status("brute force…"):
        if "brute" in wanted:
            r = grade_brute(p)
            results.append(r)
    with console.status("optimal: examples, random tests against your brute force, big inputs…"):
        if "optimal" in wanted:
            r = grade_optimal(p, oracle)
            results.append(r)
    for r in results:
        if r.status == "pass":
            passed.append(r.stage)
    if "notes" in wanted:
        r = grade_notes(p, prog.has(p, "optimal") or "optimal" in passed)
        results.append(r)
        if r.status == "pass":
            passed.append("notes")

    # Translations unlock once Optimal and Notes are passed (now or before).
    unlocked = (prog.has(p, "optimal") or "optimal" in passed) and (prog.has(p, "notes") or "notes" in passed)
    for lang in TRANSLATIONS:
        if lang in wanted:
            with console.status(f"{lang}: compiling and testing…"):
                r = grade_translation(p, lang, oracle, unlocked)
            results.append(r)
            if r.status == "pass":
                passed.append(lang)

    ui.tier_lines(results)
    prog.save()
    if any(r.status == "fail" for r in results):
        console.print(Text(f"Reproduce this exact run with: neet grade {p.lc} --seed {seed}", style="dim"))
    _apply(prog, p, [s for s in STAGES if s in passed], animate=not a.no_animation)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="neet", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-animation", action="store_true", help="skip the celebration animations")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("next")
    for name in ("show", "start", "hint", "lc"):
        sp = sub.add_parser(name)
        sp.add_argument("problem", nargs="?")
        if name == "show":
            sp.add_argument("--json", action="store_true", help="machine-readable output for editor plugins")
        if name == "hint":
            sp.add_argument("--give-up", action="store_true", help="take a hint on a solo problem (forfeits No Hands)")
    r = sub.add_parser("run")
    r.add_argument("problem", nargs="?")
    r.add_argument("which", nargs="?")
    r.add_argument("--case", help="example numbers, e.g. 1,3")
    r.add_argument("--input", help='your own input as JSON, e.g. \'{"n": 3, "edges": [[0,1]]}\'')
    r.add_argument("--random", type=int, help="run on N small random inputs")
    g = sub.add_parser("grade")
    g.add_argument("problem", nargs="?")
    g.add_argument("stages", nargs="*")
    g.add_argument("--seed", type=int)
    z = sub.add_parser("zone")
    z.add_argument("zone", nargs="?")
    sub.add_parser("badges")
    lg = sub.add_parser("log")
    lg.add_argument("-n", type=int, default=20)
    gl = sub.add_parser("goal")
    gl.add_argument("xp", type=int)
    sub.add_parser("sync")
    dc = sub.add_parser("docs", help="offline language docs: neet docs java Deque.pollFirst")
    dc.add_argument("lang", help="java, python, rust or cpp")
    dc.add_argument("query", nargs="+", help="e.g. Deque.pollFirst, collections.deque, VecDeque::pop_front, vector::push_back")
    dc.add_argument("--full", action="store_true", help="don't cut long pages")
    dc.add_argument("--json", action="store_true")
    ls = sub.add_parser("list", help="every problem with its status (use --json in editor plugins)")
    ls.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    # `neet grade rust` means "grade the current problem's Rust", not a problem called rust.
    if a.cmd == "grade" and a.problem in STAGES:
        a.stages = [a.problem, *a.stages]
        a.problem = None
    if a.cmd == "run" and a.problem and a.problem.lower() in RUN_TARGETS:
        a.which, a.problem = a.problem.lower(), None

    prog = Progress()
    if getattr(a, "json", False):
        from . import jsonapi
        try:
            if a.cmd == "list":
                jsonapi.emit(jsonapi.list_all(prog))
            elif a.cmd == "docs":
                from .docs import DocsError, lookup
                try:
                    jsonapi.emit(lookup(a.lang, " ".join(a.query), full=a.full))
                except DocsError as e:
                    jsonapi.emit(error=str(e))
            else:
                jsonapi.emit(jsonapi.show(prog, resolve(prog, a.problem, need_ready=False)))
        except SystemExit as e:
            jsonapi.emit(error=str(e.code))
        except Exception as e:  # an editor can't show a traceback nicely
            jsonapi.emit(error=f"{type(e).__name__}: {e}")
        return
    handlers = {None: cmd_dashboard, "next": cmd_next, "show": cmd_show, "start": cmd_start,
                "grade": cmd_grade, "run": cmd_run, "hint": cmd_hint, "lc": cmd_lc, "zone": cmd_zone, "badges": cmd_badges,
                "log": cmd_log, "goal": cmd_goal, "sync": cmd_sync, "list": cmd_list, "docs": cmd_docs}
    try:
        handlers[a.cmd](prog, a)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
