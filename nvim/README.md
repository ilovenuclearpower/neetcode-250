# neet.nvim

Neovim front end for the harness. Plain Lua, no dependencies. It uses
fzf-lua for the picker when that's installed, and which-key labels when
that's installed.

## Install

Add this folder to the runtimepath and call setup. In raion-nixos that's
done in `home/programs/nvim.nix`:

```lua
vim.opt.rtp:append(vim.fn.expand("~/neetcode-250/nvim"))
require("neet").setup({ root = "~/neetcode-250" })
```

## Keys (`<leader>n` …)

| key | does |
|---|---|
| `p` | pick a problem (fuzzy, with progress). Enter opens it, Ctrl-S opens it and starts the timer |
| `n` | next problem on the map |
| `t` | toggle the side panel |
| `s` | start the speedrun timer (shows the `neet start` card at the bottom) |
| `r` | run **this file** on the examples (prints show up) |
| `g` | grade **this file's** stage (brute.py → Brute, solution.py → Optimal, .java → Java, …) |
| `G` | grade every stage |
| `h` | hint |
| `d` | docs for the name under the cursor (Java, Python, Rust, C++; offline) |
| `b` `o` `j` `R` `c` `m` | jump to brute / optimal / Java / Rust / C++ / notes |

Run and grade open in a terminal split at the bottom, so colours and the
celebrations work. Press `q` there to close it. The panel refreshes when
the command finishes.

In the panel: `<Tab>` / `<S-Tab>` or `1`–`9` switch tabs, `R` refreshes,
`q` closes.

The **Docs** tab shows `neet docs` results. `:NeetDocs Deque.pollFirst` uses
the current file's language; `:NeetDocs rust VecDeque::pop_front` names it.
In the Docs tab, `K` on a name looks that up too and `<BS>` goes back.

Commands: `:Neet` (picker), `:Neet 9004 [java]`, `:Neet next`, `:Neet panel`,
`:Neet run [--case 2]`, `:Neet grade [all] [--seed N]`, `:Neet hint`,
`:Neet start`, `:Neet file rust`.

## Panel tabs (for other features, like docs or a tutor)

```lua
require("neet.panel").register_tab({
  id = "docs", title = "Docs",
  -- problem = the `neet show --json` data for the open problem (or nil)
  render = function(problem, cfg)
    return { "# Docs", "", "..." }, { --[[ optional extmarks:
      { line = 0, col = 0, end_col = 6, hl = "Title" } ]] }
  end,
})
require("neet.panel").select("docs")  -- show it
```

Call `require("neet.panel").render(require("neet").config)` to redraw after
your data changes (for example, when an async reply arrives).

## The CLI contract

The plugin only talks to `neet … --json`. Each call prints exactly one
line of JSON:

```json
{"ok": true,  "api": 1, "data": { ... }}
{"ok": false, "api": 1, "error": "No problem matches '9999'."}
```

- `neet list --json` returns `data = { player, zones, problems[] }`
- `neet docs <lang> <name> --json` returns `data = { lang, query, title,
  text (markdown), source, also[], truncated }`
- `neet show <id> --json` returns one problem: lc, title, difficulty, zone,
  ready, custom, solo, dir, stages{brute,optimal,…: bool}, done, total,
  complete, url, par_minutes, hints_used, hints_total,
  files{brute,python,java,rust,cpp,notes,readme: absolute path}, player.

`player` = xp, level, level_xp, level_need, week_xp, weekly_goal, current,
next, timer. See `harness/jsonapi.py`.
