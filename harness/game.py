"""Progress, XP, levels and badges. progress.json is your save file. It is gitignored: local only.

XP for a stage = difficulty base x stage weight
    base:    Easy 10, Medium 20, Hard 40
    weights: Brute 1, Optimal 2, Notes 1, Rust/Java/C++ 1.5 each, LeetCode 1
             (no brute stage: Optimal is worth 3)
Bonuses
    Polyglot     optimal + all three translations        2 x base
    Speedrun     optimal passes within par time of `neet start`, no hints   1 x base
    No Hands     optimal passes on a solo problem with zero hints            1 x base
    Zone clear   every problem in a zone complete         250
    Lang sweep   one language done for a whole zone       100
Level L needs 25 * L * (L + 1) XP in total.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from .spec import LANG_LABEL, ROOT, Catalog, Problem

SAVE = ROOT / "progress.json"
BASE = {"Easy": 10, "Medium": 20, "Hard": 40}
WEIGHT = {"brute": 1.0, "optimal": 2.0, "notes": 1.0, "rust": 1.5, "java": 1.5, "cpp": 1.5, "lc": 1.0}
PAR_MINUTES = {"Easy": 15, "Medium": 25, "Hard": 40}
LANG_STAGE = {"python": "optimal", "rust": "rust", "java": "java", "cpp": "cpp"}
CORE = ("brute", "optimal", "notes", "java", "rust", "cpp")  # what "complete" means


def now() -> datetime:
    return datetime.now().astimezone()


def stamp() -> str:
    return now().isoformat(timespec="seconds")


@dataclass
class Badge:
    key: str
    icon: str
    name: str
    desc: str


def all_badges(cat: Catalog) -> list[Badge]:
    b = [
        Badge("first-blood", "🩸", "First Blood", "Pass your first optimal solution"),
        Badge("hard-hitter", "🔨", "Hard Hitter", "Pass a Hard problem's optimal solution"),
        Badge("speedrun", "⚡", "Speedrunner", "Beat par time on a problem with no hints"),
        Badge("no-hands", "🙌", "No Hands", "Solve a solo problem's optimal with zero hints"),
        Badge("speedrun-10", "🏎️", "Speed Demon", "10 speedruns"),
        Badge("polyglot", "🌐", "Polyglot", "Solve one problem in all four languages"),
        Badge("polyglot-10", "🗺️", "Translator", "10 problems in all four languages"),
        Badge("polyglot-50", "📚", "Interpreter", "50 problems in all four languages"),
        Badge("notes-25", "📝", "Scholar", "Write notes for 25 problems"),
        Badge("verified-10", "✅", "Verified", "Mark 10 problems accepted on LeetCode"),
        Badge("weekly-goal", "🎯", "On Target", "Hit your weekly XP goal"),
        Badge("weekly-goal-4", "📅", "Regular", "Hit your weekly goal in 4 different weeks"),
    ]
    for lang in ("python", "java", "rust", "cpp"):
        for n, icon in ((10, "🥉"), (50, "🥈"), (100, "🥇"), (250, "💎")):
            b.append(Badge(f"{lang}-{n}", icon, f"{LANG_LABEL[lang]} {n}", f"{n} problems solved in {LANG_LABEL[lang]}"))
    for z in cat.zones:
        b.append(Badge(f"zone:{z}", "🏆", f"{z} cleared", f"Complete every problem in {z}"))
    b.append(Badge("all-250", "👑", "NeetCode 250", "Complete all 250 problems"))
    return b


def level_for(xp: int) -> tuple[int, int, int]:
    """(level, xp into this level, xp needed for the next level)."""
    lvl = 0
    while 25 * (lvl + 1) * (lvl + 2) <= xp:
        lvl += 1
    lo, hi = 25 * lvl * (lvl + 1), 25 * (lvl + 1) * (lvl + 2)
    return lvl, xp - lo, hi - lo


class Progress:
    def __init__(self) -> None:
        if SAVE.exists():
            self.d = json.loads(SAVE.read_text())
        else:
            self.d = {"version": 1, "problems": {}, "events": [], "badges": {}, "timer": None,
                      "current": None, "weekly_goal": 400, "hints": {}, "speedruns": [], "goal_weeks": []}
        self.cat = Catalog()

    def save(self) -> None:
        SAVE.write_text(json.dumps(self.d, indent=1, sort_keys=True) + "\n")

    # ------------------------------------------------------------ queries
    def stages(self, prob: Problem) -> dict:
        return self.d["problems"].get(str(prob.lc), {})

    def has(self, prob: Problem, stage: str) -> bool:
        return stage in self.stages(prob)

    def required(self, prob: Problem) -> tuple[str, ...]:
        if not prob.ready:
            return CORE
        skip = set(prob.spec.skip) | (set() if prob.spec.brute else {"brute"})
        return tuple(s for s in CORE if s not in skip)

    def langs_of(self, prob: Problem) -> tuple[str, ...]:
        """The solve stages this problem has: optimal plus every translation LeetCode offers."""
        return tuple(s for s in ("optimal", "rust", "java", "cpp") if s in self.required(prob))

    def done_count(self, prob: Problem) -> tuple[int, int]:
        req = self.required(prob)
        return sum(self.has(prob, s) for s in req), len(req)

    def complete(self, prob: Problem) -> bool:
        d, n = self.done_count(prob)
        return d == n

    def lang_done(self, prob: Problem, lang: str) -> bool:
        # A language LeetCode doesn't offer for this problem counts as done for sweeps.
        if prob.ready and LANG_STAGE[lang] in prob.spec.skip:
            return True
        return self.has(prob, LANG_STAGE[lang])

    @property
    def xp(self) -> int:
        return sum(e["xp"] for e in self.d["events"])

    def week_xp(self) -> int:
        start = now().replace(hour=0, minute=0, second=0, microsecond=0)
        start -= timedelta(days=start.weekday())
        return sum(e["xp"] for e in self.d["events"] if datetime.fromisoformat(e["at"]) >= start)

    def week_key(self) -> str:
        y, w, _ = now().isocalendar()
        return f"{y}-W{w:02d}"

    # ------------------------------------------------------------ updates
    def _event(self, xp: int, what: str) -> dict:
        e = {"at": stamp(), "xp": int(xp), "what": what}
        self.d["events"].append(e)
        return e

    def stage_xp(self, prob: Problem, stage: str) -> int:
        w = WEIGHT[stage]
        if stage == "optimal" and prob.ready and not prob.spec.brute:
            w = 3.0
        return int(BASE[prob.difficulty] * w)

    def record(self, prob: Problem, stage: str) -> list[dict]:
        """Mark a stage passed. Returns the XP events it earned (empty if already had)."""
        if self.has(prob, stage):
            return []
        before_complete = self.complete(prob)
        zone_langs_before = {lang: self.zone_lang_done(prob.zone, lang) for lang in LANG_STAGE}
        self.d["problems"].setdefault(str(prob.lc), {})[stage] = stamp()
        events = [self._event(self.stage_xp(prob, stage), f"{prob.title} · {stage}")]
        base = BASE[prob.difficulty]

        if stage == "optimal":
            t = self.d.get("timer")
            if t and t.get("lc") == prob.lc and not self.d["hints"].get(str(prob.lc)):
                mins = (now() - datetime.fromisoformat(t["start"])).total_seconds() / 60
                if mins <= PAR_MINUTES[prob.difficulty]:
                    self.d["speedruns"].append({"lc": prob.lc, "minutes": round(mins, 1), "at": stamp()})
                    events.append(self._event(base, f"⚡ Speedrun: {prob.title} in {mins:.0f} min"))
            if t and t.get("lc") == prob.lc:
                self.d["timer"] = None
            if prob.solo and not self.d["hints"].get(str(prob.lc)):
                self.d.setdefault("no_hands", []).append({"lc": prob.lc, "at": stamp()})
                events.append(self._event(base, f"🙌 No Hands: {prob.title}, solved cold"))

        if stage in ("optimal", "rust", "java", "cpp") and all(
                self.has(prob, s) for s in self.langs_of(prob)):
            events.append(self._event(2 * base, f"🌐 Polyglot: {prob.title}"))
        for lang in LANG_STAGE:
            if not zone_langs_before[lang] and self.zone_lang_done(prob.zone, lang):
                events.append(self._event(100, f"{LANG_LABEL[lang]} sweep: {prob.zone}"))
        if not before_complete and self.complete(prob) and self.zone_complete(prob.zone):
            events.append(self._event(250, f"🏆 Zone cleared: {prob.zone}"))
        return events

    def zone_complete(self, zone: str) -> bool:
        return all(self.complete(p) for p in self.cat.zone_problems(zone))

    def zone_lang_done(self, zone: str, lang: str) -> bool:
        return all(self.lang_done(p, lang) for p in self.cat.zone_problems(zone))

    def check_badges(self) -> list[Badge]:
        got = self.d["badges"]
        new: list[Badge] = []
        probs = self.cat.problems

        def award(key: str) -> None:
            if key not in got:
                got[key] = stamp()
                new.append(next(b for b in all_badges(self.cat) if b.key == key))

        opt = [p for p in probs if self.has(p, "optimal")]
        if opt:
            award("first-blood")
        if any(p.difficulty == "Hard" for p in opt):
            award("hard-hitter")
        if self.d.get("no_hands"):
            award("no-hands")
        sr = len(self.d["speedruns"])
        if sr >= 1:
            award("speedrun")
        if sr >= 10:
            award("speedrun-10")
        poly = sum(all(self.has(p, s) for s in self.langs_of(p)) for p in probs if self.has(p, "optimal"))
        for n, key in ((1, "polyglot"), (10, "polyglot-10"), (50, "polyglot-50")):
            if poly >= n:
                award(key)
        if sum(self.has(p, "notes") for p in probs) >= 25:
            award("notes-25")
        if sum(self.has(p, "lc") for p in probs) >= 10:
            award("verified-10")
        for lang in LANG_STAGE:
            c = sum(self.has(p, LANG_STAGE[lang]) for p in probs)
            for n in (10, 50, 100, 250):
                if c >= n:
                    award(f"{lang}-{n}")
        for z in self.cat.zones:
            if self.zone_complete(z):
                award(f"zone:{z}")
        if all(self.complete(p) for p in probs):
            award("all-250")
        if self.week_xp() >= self.d["weekly_goal"]:
            wk = self.week_key()
            if wk not in self.d["goal_weeks"]:
                self.d["goal_weeks"].append(wk)
            award("weekly-goal")
            if len(self.d["goal_weeks"]) >= 4:
                award("weekly-goal-4")
        return new

    # ------------------------------------------------------------ navigation
    def next_step(self, prob: Problem) -> Optional[str]:
        for s in self.required(prob):
            if not self.has(prob, s):
                return s
        return None

    def next_problem(self) -> Optional[Problem]:
        """The current problem if unfinished, else the first unfinished ready problem."""
        cur = self.d.get("current")
        if cur and cur in self.cat.by_lc:
            p = self.cat.by_lc[cur]
            if p.ready and not self.complete(p):
                return p
        for p in self.cat.problems:
            if p.ready and not self.complete(p):
                return p
        return None
