# neetcode-250

A practice harness for the [NeetCode 250](https://neetcode.io/practice), plus a
**Specials** zone of interview topics: solve each problem in Python first,
write down why it works, then translate it to Java, Rust and C++ (Java first: it may be the interview language). Everything
is tested offline, and a grid that fills in tracks how far you've got.

```
neet            # the dashboard
neet next       # what to do now
neet run        # run your code on the examples and see what it prints
neet grade      # test your work on the current problem
```

## Setup

On the study box everything is already installed by the NixOS config
(`home/development.nix`). Elsewhere: `nix develop` (or `direnv allow` once,
with direnv installed).

Put `bin/` on your PATH, or run `./bin/neet`. The devShell and `.envrc` do
that for you.

## The loop

Every problem is a quest with seven steps:

| Step | File | Passes when |
|---|---|---|
| **Brute** | `python/brute.py` | it passes the examples. Slow is fine. |
| **Optimal** | `python/solution.py` | it passes the examples, **agrees with your brute force** on hundreds of random inputs, and is fast enough on big ones |
| **Notes** | `notes.md` | every section is filled in (unlocks after Optimal) |
| **Java** | `java/Solution.java` | it matches your Python on the same inputs, and is fast enough |
| **Rust** | `rust/src/solution.rs` | same |
| **C++** | `cpp/solution.hpp` | same, with AddressSanitizer catching memory bugs |
| **LeetCode** | | you ran `neet lc` after it was accepted there (bonus) |

The translations unlock once Optimal and Notes are done. That's on purpose:
if you can't explain why it works, translating it is just syntax.

### Why write a brute force?

It's the answer key. You'll trust the obviously correct slow version, and the
grader uses it to check your clever version on hundreds of random inputs.
Competitive programmers call this stress testing. Your Python answers then
become the answer key for your translations, so nobody has to hand you a
solution.

### Big inputs

Speed tests often use inputs **bigger than LeetCode's limits**, so that an
O(n^2) algorithm fails even in C++. If a speed test fails, check your
complexity before you start micro-optimizing.

### Debugging with print

`print()` / `System.out.println` / `println!` / `cout` all work. `neet run`
shows exactly what your code printed for each example, next to its answer:

```
neet run                         # the stage you're on, all examples
neet run brute --case 2          # just example 2
neet run java --input '{"n": 3, "edges": [[0, 1], [1, 0]]}'
```

`neet run` never touches your progress; `neet grade` is the real test (it
ignores prints).

### When a test fails

The grader prints the **smallest** failing input, what it expected, and what
you returned. Random tests use a new seed each run; the failure message shows
how to repeat the exact run: `neet grade 1 --seed 12345`.

## Commands

```
neet                     dashboard: grid, level, weekly goal, next quest
neet next                pick up your next quest
neet show [problem]      problem card: summary, examples, your progress
neet list [--json]        every problem with its status (--json for editor plugins)
neet start [problem]     start the speedrun timer
neet run [problem] [which] [--case 1,3] [--input JSON] [--random N]
                         run on the examples and show prints + answers;
                         which: brute python java rust cpp (default: what you're on)
neet grade [problem] [stage ...]
                         test; stages: brute optimal notes java rust cpp
neet grade rust          just the Rust translation of the current problem
neet hint [problem]      next hint (cancels the speedrun bonus)
neet lc [problem]        mark accepted on LeetCode
neet zone [zone]         a zone's problems and their quest rows
neet badges              badges earned and still locked
neet log                 recent XP
neet goal 500            weekly XP goal
neet sync                create any missing stub files (never overwrites)
neet docs <lang> <name>  offline docs, see below
```

A problem can be its LeetCode number (`1`), slug (`two-sum`) or part of its
title (`anagram`). Leave it out to mean the one you're on.

## Docs

`neet docs` looks things up in each language's own documentation, offline.
No network and no AI, so it's fair game on any problem, SOLO ones included.

```
neet docs java Deque.pollFirst         Javadoc, from the JDK's src.zip
neet docs java HashMap                 the class, plus a list of its methods
neet docs python collections.deque     pydoc
neet docs rust VecDeque::pop_front     the std doc comments
neet docs rust Vec::sort_unstable      (Vec and String fall through to slice and str)
neet docs cpp vector::push_back        cppreference
neet docs cpp sort --full              long pages are cut at 160 lines unless --full
```

Inherited Java methods are followed to where they're documented, so
`PriorityQueue.poll` shows `Queue.poll`'s Javadoc.

Where the docs come from, and how to point at them by hand if they're
somewhere unusual:

| Language | Source | Found via | Override |
|---|---|---|---|
| Java | the JDK's `lib/src.zip` | `JAVA_HOME`, else the `javac` on PATH | `NEET_JDK_SRC` |
| Python | `pydoc` | the Python running `neet` | |
| Rust | std sources (`rustPlatform.rustLibSrc` on Nix, `rust-src` with rustup) | `RUST_SRC_PATH`, else `rustc --print sysroot` | `RUST_SRC_PATH` |
| C++ | the `cppreference-doc` package | your Nix profile, `/run/current-system/sw` | `CPPREFERENCE_DIR` |

The dev shell and the `neet` package (`programs.neet` in home-manager) set
all of these, so with either there's nothing to do. If you run `bin/neet`
straight from the checkout instead, add this to your home-manager config:

```nix
home.packages = [ pkgs.cppreference-doc ];
home.sessionVariables.RUST_SRC_PATH = "${pkgs.rustPlatform.rustLibSrc}";
```

## XP

- Stage XP is difficulty base (Easy 10, Medium 20, Hard 40) times the stage
  weight: Brute 1, Optimal 2, Notes 1, each translation 1.5, LeetCode 1.
- **Polyglot**: all four languages on one problem, +2x base.
- **Speedrun**: Optimal passes within par time (15/25/40 min) of
  `neet start`, with no hints, +1x base.
- **No Hands** 🙌: solo problems (marked SOLO) lock their hints. Pass
  Optimal with zero hints for +1x base and the No Hands badge.
  `neet hint <id> --give-up` unlocks them and forfeits the bonus.
- **Zone clear** +250, **language sweep** of a zone +100.
- There's a weekly goal instead of a daily streak, on purpose: missing a day
  shouldn't feel like losing everything.

`progress.json` is your save file. It lives only on your machine and git
ignores it, so grading never leaves your checkout dirty and `git pull` always
works. Back it up yourself if you care about it, for example
`cp progress.json ~/progress.backup.json`. (`flake.lock` is ignored too: nix
writes one the first time the dev shell loads, pinned to whatever nixpkgs it
fetched.)

## On another machine

Any Linux with Nix and home-manager (e.g. Amazon Linux 2): see
[docs/home-manager.md](docs/home-manager.md). Coding agents on such a box
follow [AGENTS.md](AGENTS.md): coach, don't solve.

## In Neovim

`nvim/` is a small plugin: a problem picker, a side panel with the title card
and problem text, and keys for run, grade, hint and jumping between
languages. See [nvim/README.md](nvim/README.md).

## Pasting into LeetCode

Each solution file has one line that only exists for the local harness:

- Rust: `use super::*;`
- C++: `#include "neet_prelude.hpp"`

Leave that line out and the rest is exactly what LeetCode expects.
Java's `import java.util.*;` and Python's imports are fine to keep.

## Layout

```
catalog.json            the 250 + Specials, in roadmap order
problems/<zone>/<id>-<slug>/
  README.md             the problem, in our own words, with a link
  spec.toml             signature, grading rules, hints
  cases.json            hand-written examples and edge cases
  gen.py                random input generator (small and big)
  check.py              custom checker, when many answers are valid
  python/ rust/ java/ cpp/ notes.md   your work
harness/                the grader, code generators, dashboard
runtime/                ListNode/TreeNode and I/O for each language
```

Problems are added zone by zone. Ones that aren't built yet show as `·` on
the grid.
