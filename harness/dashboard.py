"""Everything you see: the grid, quest rows, and the celebrations."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Optional

from rich import box
from rich.console import Console, Group
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .game import LANG_STAGE, PAR_MINUTES, Progress, all_badges, level_for
from .grade import STAGE_LABEL, STAGES, StageResult
from .spec import LANG_LABEL, LANGS, ROOT, Problem

console = Console(highlight=False)

# Partial progress runs from cool to warm; finished is green, LeetCode-verified is gold.
RAMP = ["#4a5a8a", "#4f74c4", "#3f95dc", "#2fb5d6", "#33cfb0"]
DONE, GOLD, EMPTY, LOCKED = "#3ddc68", "#ffcc33", "#5c6370", "#3a3f4b"
DIFF_COLOR = {"Easy": "#3ddc68", "Medium": "#ffb347", "Hard": "#ff5f5f"}


def cell(prog: Progress, p: Problem) -> Text:
    if not p.ready:
        return Text("·", style=LOCKED)
    d, n = prog.done_count(p)
    if d == 0:
        return Text("□", style=EMPTY)
    if d == n:
        return Text("■", style=GOLD if prog.has(p, "lc") else DONE)
    return Text("■", style=RAMP[min(len(RAMP) - 1, int((d - 1) / max(1, n - 1) * len(RAMP)))])


def bar(frac: float, width: int, color: str, empty: str = "#2c313a") -> Text:
    filled = round(frac * width)
    t = Text("█" * filled, style=color)
    t.append("█" * (width - filled), style=empty)
    return t


def level_bar(xp: int, width: int = 28) -> Text:
    lvl, into, need = level_for(xp)
    t = Text(f"Lv {lvl:<3}", style="bold #c792ea")
    t.append_text(bar(into / need, width, "#c792ea"))
    t.append(f" {into}/{need} XP", style="#c792ea")
    return t


def header(prog: Progress) -> Panel:
    xp = prog.xp
    goal = prog.d["weekly_goal"]
    wk = prog.week_xp()
    complete = sum(prog.complete(p) for p in prog.cat.problems)
    counts = [prog.done_count(p) for p in prog.cat.problems]
    stages_done, stages_total = sum(d for d, _ in counts), sum(n for _, n in counts)
    t = Text()
    t.append_text(level_bar(xp))
    t.append("    This week ", style="#82aaff")
    t.append_text(bar(min(1.0, wk / goal), 16, "#82aaff"))
    t.append(f" {wk}/{goal}", style="#82aaff")
    if wk >= goal:
        t.append(" 🎯", style="bold")
    t.append("\n")
    t.append(f"{xp:,} XP total", style="dim")
    t.append(f"   {complete}/{len(prog.cat.problems)} problems complete   {stages_done}/{stages_total} quest steps   "
             f"{len(prog.d['badges'])} badges", style="dim")
    return Panel(t, title="[bold]NEETCODE 250 + SPECIALS[/]", title_align="left", border_style="#c792ea", box=box.ROUNDED)


def grid(prog: Progress) -> Table:
    tbl = Table(box=box.SIMPLE_HEAD, pad_edge=False, expand=False, header_style="bold dim")
    tbl.add_column("Zone", style="bold", no_wrap=True)
    tbl.add_column("Problems", no_wrap=True)
    tbl.add_column("Done", justify="right", no_wrap=True)
    for lang in LANGS:
        tbl.add_column(LANG_LABEL[lang], no_wrap=True)
    totals = {lang: 0 for lang in LANGS}
    total_complete = 0
    for z in prog.cat.zones:
        probs = prog.cat.zone_problems(z)
        squares = Text()
        for p in probs:
            squares.append_text(cell(prog, p))
        done = sum(prog.complete(p) for p in probs)
        total_complete += done
        name_style = "bold " + (GOLD if done == len(probs) else "white")
        row = [Text(z, style=name_style), squares,
               Text(f"{done}/{len(probs)}", style=DONE if done == len(probs) else "dim")]
        for lang in LANGS:
            c = sum(prog.lang_done(p, lang) for p in probs)
            totals[lang] += c
            t = bar(c / len(probs), 6, DONE if c == len(probs) else "#82aaff")
            t.append(f" {c:>2}", style="dim")
            row.append(t)
        tbl.add_row(*row)
    total = len(prog.cat.problems)
    foot = [Text("All", style="bold"), Text(""), Text(f"{total_complete}/{total}", style="bold")]
    for lang in LANGS:
        t = bar(totals[lang] / total, 6, "#c792ea")
        t.append(f" {totals[lang]:>3}", style="bold")
        foot.append(t)
    tbl.add_row(*foot, end_section=True)
    return tbl


def legend() -> Text:
    t = Text("  ")
    for glyph, style, label in (("·", LOCKED, "coming soon"), ("□", EMPTY, "not started"),
                                ("■", RAMP[1], "in progress"), ("■", DONE, "complete"),
                                ("■", GOLD, "complete + LeetCode ✓")):
        t.append(glyph, style=style)
        t.append(f" {label}   ", style="dim")
    return t


STEP_HELP = {
    "brute": "write the brute force in python/brute.py",
    "optimal": "write the optimal solution in python/solution.py",
    "notes": "fill in notes.md (pattern, insight, complexity)",
    "rust": "translate to Rust in rust/src/solution.rs",
    "java": "translate to Java in java/Solution.java",
    "cpp": "translate to C++ in cpp/solution.hpp",
}


def next_panel(prog: Progress) -> Panel:
    p = prog.next_problem()
    if p is None:
        return Panel("Every ready problem is complete. Ask Claude to build the next zone!",
                     title="Next quest", border_style=GOLD)
    step = prog.next_step(p)
    t = Text()
    t.append(f"{p.lc}. {p.title}", style="bold")
    t.append(f"  {p.difficulty}", style=DIFF_COLOR[p.difficulty])
    t.append(f"  {p.zone}\n", style="dim")
    t.append_text(quest_row(prog, p))
    t.append(f"\n→ {STEP_HELP[step]}", style="bold #82aaff")
    t.append(f"\n  {p.dir.relative_to(ROOT)}/", style="dim")
    t.append("\n  neet start · neet grade · neet hint", style="dim")
    return Panel(t, title="Next quest", title_align="left", border_style="#82aaff")


def recent(prog: Progress, n: int = 4) -> Optional[Panel]:
    ev = prog.d["events"][-n:]
    if not ev:
        return None
    t = Text()
    for e in reversed(ev):
        t.append(f"+{e['xp']:<4}", style="bold #c3e88d")
        t.append(f"{e['what']}\n", style="dim")
    return Panel(t, title="Recent", title_align="left", border_style="#3a3f4b")


def labs_panel() -> Optional[Panel]:
    """The NixOS labs at a glance, read from the labs repo's summary.json.

    The labs CLI rewrites that file after every change, so this costs one
    small file read and never runs the labs CLI. Point NEET_LABS at the
    labs repo if it isn't ~/nixos-labs.
    """
    root = Path(os.environ.get("NEET_LABS", "~/nixos-labs")).expanduser()
    try:
        s = json.loads((root / "summary.json").read_text())
    except (OSError, ValueError):
        return None
    t = Text(f"Lv {s['level']:<3}", style="bold #7ebae4")
    t.append_text(bar(s["level_xp"] / max(1, s["level_need"]), 16, "#7ebae4"))
    t.append(f" {s['level_xp']}/{s['level_need']} XP   week {s['week_xp']}/{s['weekly_goal']}"
             f"   {s['labs_done']}/{s['labs_total']} labs", style="#7ebae4")
    if s.get("streak"):
        t.append(f"   🔥 {s['streak']}", style="bold #ff9e64")
    for z in s.get("zones", []):
        t.append(f"\n{z['name']:<18} ", style="bold")
        for c in z["cells"]:
            n = c.count("1")
            t.append("■ " if n == len(c) else ("■ " if n else "□ "),
                     style=DONE if n == len(c) else (RAMP[2] if n else EMPTY))
        t.append(f" {z['done']}/{z['total']}", style="dim")
    nxt = s.get("next")
    if nxt:
        t.append(f"\n→ {nxt['id']} {nxt['title']} · {nxt['step']}   (lab next)", style="dim")
    return Panel(t, title="NixOS Labs", title_align="left", border_style="#7ebae4")


def show_dashboard(prog: Progress) -> None:
    console.print(header(prog))
    console.print(grid(prog))
    console.print(legend())
    console.print(next_panel(prog))
    r = recent(prog)
    if r:
        console.print(r)
    lp = labs_panel()
    if lp:
        console.print(lp)


# ------------------------------------------------------------ quest rows

def stage_cell(prog: Progress, p: Problem, stage: str, flash: bool = False) -> Text:
    label = STAGE_LABEL[stage]
    if ((stage == "brute" and p.ready and not p.spec.brute) or (stage == "lc" and p.custom)
            or (p.ready and stage in p.spec.skip)):
        return Text(f" {label} – ", style=LOCKED)
    if prog.has(p, stage):
        style = f"bold black on {GOLD if stage == 'lc' else DONE}"
        if flash:
            style = "bold black on white"
        return Text(f" ✓ {label} ", style=style)
    if stage in ("rust", "java", "cpp"):
        unlocked = prog.has(p, "optimal") and prog.has(p, "notes")
    elif stage in ("notes", "lc"):
        unlocked = prog.has(p, "optimal")
    else:
        unlocked = True
    if not unlocked:
        return Text(f" 🔒{label} ", style=f"{EMPTY} on #262a33")
    return Text(f" · {label} ", style="#abb2bf on #2c313a")


def quest_row(prog: Progress, p: Problem, flash: tuple = ()) -> Text:
    t = Text()
    for s in STAGES:
        t.append_text(stage_cell(prog, p, s, s in flash))
        t.append(" ")
    return t


def show_problem(prog: Progress, p: Problem) -> None:
    t = Text()
    t.append(f"{p.lc}. {p.title}", style="bold")
    t.append(f"   {p.difficulty}", style=DIFF_COLOR[p.difficulty])
    t.append(f"   {p.zone}", style="dim")
    if p.premium:
        t.append("   (LeetCode Premium; free on NeetCode)", style="dim")
    if p.custom:
        t.append("\nA Specials problem: written for you, not on LeetCode.\n", style="dim")
        if p.solo:
            t.append("🙌 SOLO: no hands. Hints are locked; solve it cold for the No Hands bonus.\n", style="bold #ff2a6d")
    else:
        t.append(f"\n{p.url}\n{p.neetcode_url}\n", style="dim underline")
    t.append_text(quest_row(prog, p))
    hints_used = prog.d["hints"].get(str(p.lc), 0)
    if p.ready:
        t.append(f"\nPar time {PAR_MINUTES[p.difficulty]} min · hints used {hints_used}/{len(p.spec.hints)}",
                 style="dim")
    parts = [t]
    readme = p.dir / "README.md"
    if readme.exists():
        parts.append(Markdown(readme.read_text()))
    elif not p.ready:
        parts.append(Text("\nThis problem isn't built yet. It's on the map so you can see what's coming.",
                          style="dim"))
    step = prog.next_step(p) if p.ready else None
    if step:
        parts.append(Text(f"\n→ next: {STEP_HELP[step]}", style="bold #82aaff"))
    console.print(Panel(Group(*parts), border_style="#82aaff", box=box.ROUNDED))


def show_zone(prog: Progress, zone: str) -> None:
    tbl = Table(box=box.SIMPLE_HEAD, title=zone, title_style="bold", header_style="bold dim")
    tbl.add_column("#", justify="right")
    tbl.add_column("Problem")
    tbl.add_column("Diff")
    tbl.add_column("Quest")
    for p in prog.cat.zone_problems(zone):
        row = quest_row(prog, p) if p.ready else Text("coming soon", style=LOCKED)
        tbl.add_row(str(p.lc), p.title, Text(p.difficulty, style=DIFF_COLOR[p.difficulty]), row)
    console.print(tbl)


def show_badges(prog: Progress) -> None:
    got = prog.d["badges"]
    tbl = Table(box=box.SIMPLE_HEAD, header_style="bold dim", title=f"Badges {len(got)}", title_style="bold")
    tbl.add_column("")
    tbl.add_column("Badge")
    tbl.add_column("How")
    tbl.add_column("Earned", style="dim")
    for b in all_badges(prog.cat):
        if b.key in got:
            tbl.add_row(b.icon, Text(b.name, style="bold"), b.desc, got[b.key][:10])
        else:
            tbl.add_row(Text("?", style=LOCKED), Text(b.name, style=LOCKED), Text(b.desc, style=LOCKED), "")
    console.print(tbl)


# ------------------------------------------------------------ grading output

def tier_lines(results: list[StageResult]) -> None:
    for r in results:
        label = STAGE_LABEL[r.stage]
        if r.status == "pass":
            head = Text(f"✓ {label}", style=f"bold {DONE}")
        elif r.status == "fail":
            head = Text(f"✗ {label}", style="bold #ff5f5f")
        elif r.status == "locked":
            head = Text(f"🔒 {label}", style=EMPTY)
        else:
            head = Text(f"· {label}", style=EMPTY)
        if r.note:
            head.append(f"  {r.note}", style="dim")
        console.print(head)
        for t in r.tiers:
            mark = Text("    ✓ " if t.passed else "    ✗ ", style=DONE if t.passed else "#ff5f5f")
            first, _, rest = t.detail.partition("\n")
            mark.append(f"{t.name}: ", style="bold")
            mark.append(first)
            console.print(mark)
            if rest:
                console.print(Text(rest, style="#e5c07b"), soft_wrap=True)


def celebrate(prog: Progress, p: Problem, new_stages: list[str], events: list[dict], xp_before: int,
              zone_before: float, badges: list, animate: bool) -> None:
    if not new_stages:
        return
    gained = sum(e["xp"] for e in events)
    lvl_before = level_for(xp_before)[0]
    xp_after = prog.xp
    lvl_after = level_for(xp_after)[0]

    console.print()
    if animate and console.is_terminal:
        # Flip each new cell on one at a time, then roll the XP bar up.
        shown: set = set()
        saved = {s: prog.d["problems"][str(p.lc)].pop(s) for s in new_stages}
        with Live(quest_row(prog, p), console=console, refresh_per_second=30, transient=False) as live:
            time.sleep(0.25)
            for s in new_stages:
                prog.d["problems"][str(p.lc)][s] = saved[s]
                shown.add(s)
                live.update(quest_row(prog, p, flash=(s,)))
                time.sleep(0.18)
                live.update(quest_row(prog, p))
                time.sleep(0.12)
        steps = 24
        with Live(level_bar(xp_before), console=console, refresh_per_second=60) as live:
            for i in range(1, steps + 1):
                live.update(level_bar(xp_before + round(gained * i / steps)))
                time.sleep(0.03)
    else:
        console.print(quest_row(prog, p))
        console.print(level_bar(xp_after))

    for e in events:
        console.print(Text(f"  +{e['xp']} XP  ", style="bold #c3e88d") + Text(e["what"], style="white"))

    zone_after = zone_fraction(prog, p.zone)
    zt = Text(f"  {p.zone}  ", style="bold")
    zt.append(f"{zone_before:.0%} → ", style="dim")
    zt.append(f"{zone_after:.0%}", style=f"bold {DONE}")
    console.print(zt)

    if lvl_after > lvl_before:
        console.print(Panel(Text(f"LEVEL UP!  {lvl_before} → {lvl_after}", justify="center",
                                 style="bold #c792ea"), border_style="#c792ea", box=box.DOUBLE))
    for b in badges:
        console.print(Panel(Text(f"{b.icon}  {b.name}\n{b.desc}", justify="center", style="bold"),
                            title="Badge unlocked", border_style=GOLD, box=box.HEAVY))
    if prog.complete(p):
        console.print(Text(f"  ★ {p.title} complete!", style=f"bold {GOLD}"))
    else:
        step = prog.next_step(p)
        if step:
            console.print(Text(f"  → next: {STEP_HELP[step]}", style="bold #82aaff"))


def zone_fraction(prog: Progress, zone: str) -> float:
    probs = prog.cat.zone_problems(zone)
    counts = [prog.done_count(p) for p in probs]
    return sum(d for d, _ in counts) / sum(n for _, n in counts)
