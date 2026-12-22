-- neet.nvim: drive the NeetCode harness from Neovim.
--   require("neet").setup({ root = "~/neetcode-250" })
-- See nvim/README.md for keys and the panel-tab API.
local api = require("neet.api")
local panel = require("neet.panel")

local M = {}

local defaults = {
  root = vim.env.NEET_ROOT or "~/neetcode-250",
  cmd = nil,                 -- defaults to <root>/bin/neet
  prefix = "<leader>n",      -- set to false to skip the default keymaps
  panel = { side = "left", width = 64, auto_open = true },
  term = { height = 16 },
  default_lang = "python",   -- which file :Neet open lands in
}

M.config = vim.deepcopy(defaults)

-- Files you can jump between, in quest order. Key = harness stage/lang name.
M.langs = {
  { key = "brute",  label = "Brute",  run = "brute" },
  { key = "python", label = "Python", run = "python", stage = "optimal" },
  { key = "java",   label = "Java",   run = "java" },
  { key = "rust",   label = "Rust",   run = "rust" },
  { key = "cpp",    label = "C++",    run = "cpp" },
  { key = "notes",  label = "Notes" },
}

local STAGE_LABEL = { brute = "Brute", optimal = "Optimal", notes = "Notes", java = "Java",
                      rust = "Rust", cpp = "C++", lc = "LeetCode" }
local STAGE_ORDER = { "brute", "optimal", "notes", "java", "rust", "cpp", "lc" }

local function notify(msg, level) vim.notify(msg, level or vim.log.levels.INFO, { title = "neet" }) end

---------------------------------------------------------------- current problem

-- The problem a buffer belongs to, from its path: .../problems/NN-zone/LLLL-slug/...
function M.problem_of_buf(buf)
  local path = vim.api.nvim_buf_get_name(buf or 0)
  local lc = path:match("/problems/%d%d%-[^/]+/(%d+)%-[^/]+/")
  return lc and tonumber(lc) or nil
end

-- Which file of the problem a buffer is: brute | python | java | rust | cpp | notes
function M.lang_of_buf(buf)
  local path = vim.api.nvim_buf_get_name(buf or 0)
  if path:match("/python/brute%.py$") then return "brute" end
  if path:match("/python/[^/]+%.py$") then return "python" end
  if path:match("%.java$") then return "java" end
  if path:match("%.rs$") then return "rust" end
  if path:match("%.[ch]pp$") then return "cpp" end
  if path:match("/notes%.md$") then return "notes" end
end

function M.current_lc()
  local lc = M.problem_of_buf(0)
  if lc then return lc end
  if panel.state.problem then return panel.state.problem.lc end
end

---------------------------------------------------------------- problem tab

local function bar(have, need, width)
  local n = need > 0 and math.floor(width * have / need + 0.5) or 0
  return string.rep("█", n) .. string.rep("░", width - n)
end

local function problem_tab(p, cfg)
  if not p then
    return { "# neet", "", "No problem open. `:Neet list` or `" .. tostring(cfg.prefix) .. "p` to pick one." }
  end
  local L, marks = {}, {}
  local function add(s) table.insert(L, s) end
  add(("# %d. %s"):format(p.lc, p.title))
  add("")
  add(("**%s** · %s · par %d min · hints %d/%d"):format(p.difficulty, p.zone, p.par_minutes or 0,
      p.hints_used or 0, p.hints_total or 0))
  local diff_hl = ({ Easy = "NeetEasy", Medium = "NeetMedium", Hard = "NeetHard" })[p.difficulty]
  table.insert(marks, { line = #L - 1, col = 0, end_col = #p.difficulty + 4, hl = diff_hl })
  if p.solo then
    add("")
    add("🙌 **SOLO**: no hands. Hints are locked; solve it cold for the No Hands bonus.")
    table.insert(marks, { line = #L - 1, col = 0, end_col = #L[#L], hl = "NeetSolo" })
  end
  add("")
  -- quest row, one cell per stage, coloured by state
  local row, col = "", 0
  local cells = {}
  for _, s in ipairs(STAGE_ORDER) do
    if not (s == "lc" and p.custom) then
      local done = p.stages and p.stages[s]
      local skipped = vim.tbl_contains(p.skip or {}, s)
      local cell = skipped and (STAGE_LABEL[s] .. " –") or ((done and "✓ " or "· ") .. STAGE_LABEL[s])
      done = done or skipped
      table.insert(cells, { col = #row, len = #cell, done = done })
      row = row .. cell .. "   "
    end
  end
  add(row)
  for _, c in ipairs(cells) do
    table.insert(marks, { line = #L - 1, col = c.col, end_col = c.col + c.len, hl = c.done and "NeetDone" or "NeetTodo" })
  end
  local pl = p.player or {}
  if pl.level then
    add("")
    add(("Lv %d  %s  %d/%d XP   ·   week %d/%d"):format(pl.level, bar(pl.level_xp, pl.level_need, 20),
        pl.level_xp, pl.level_need, pl.week_xp or 0, pl.weekly_goal or 0))
    table.insert(marks, { line = #L - 1, col = 0, end_col = #L[#L], hl = "NeetXP" })
  end
  if pl.timer and pl.timer.lc == p.lc then
    add(("⏱  speedrun timer: %d of %d min used (as of last refresh, R)"):format(
      math.floor(pl.timer.elapsed_min or 0), p.par_minutes or 0))
  end
  if p.url then add(""); add(p.url) end
  add("")
  add("---")
  add("")
  if not p.ready then
    add("_Not built yet. Ask Claude for the " .. p.zone .. " zone._")
  elseif p.files and p.files.readme then
    for _, l in ipairs(vim.fn.readfile(p.files.readme)) do add(l) end
  end
  return L, marks
end

panel.register_tab({ id = "problem", title = "Problem", render = problem_tab })

---------------------------------------------------------------- actions

function M.refresh(lc)
  lc = lc or (panel.state.problem and panel.state.problem.lc)
  if not lc then return end
  local p, err = api.show(M.config, lc)
  if not p then return notify(err, vim.log.levels.ERROR) end
  panel.state.problem = p
  if panel.is_open() then panel.render(M.config) end
  return p
end

-- Edit a file of the problem in the main (non-panel) window.
local function edit(path)
  if panel.is_open() and vim.api.nvim_get_current_win() == panel.state.win then
    vim.cmd("wincmd p")
    if vim.api.nvim_get_current_win() == panel.state.win then vim.cmd("wincmd l") end
  end
  vim.cmd("edit " .. vim.fn.fnameescape(path))
end

function M.open(lc, lang)
  local p = M.refresh(lc)
  if not p then return end
  if p.ready then
    local f = p.files[lang or M.config.default_lang] or p.files.python
    if f then edit(f) end
  end
  if M.config.panel.auto_open or panel.is_open() then panel.open(M.config) end
end

function M.file(lang)
  local p = panel.state.problem
  local lc = M.current_lc()
  if not p or p.lc ~= lc then p = M.refresh(lc) end
  if not p then return notify("No problem open", vim.log.levels.WARN) end
  local f = p.files and p.files[lang]
  if not f then return notify(("%d has no %s file"):format(p.lc, lang), vim.log.levels.WARN) end
  edit(f)
end

function M.next()
  local d, err = api.list(M.config)
  if not d then return notify(err, vim.log.levels.ERROR) end
  if not d.player.next then return notify("Nothing left in the ready zones!") end
  M.open(d.player.next)
end

function M.pick()
  local d, err = api.list(M.config)
  if not d then return notify(err, vim.log.levels.ERROR) end
  local items, by_line = {}, {}
  for _, p in ipairs(d.problems) do
    local mark = p.complete and "✓" or (p.ready and (p.done .. "/" .. p.total) or "·")
    local line = ("%5d  %-4s  %-6s  %-22s %s%s"):format(p.lc, mark, p.difficulty, p.zone, p.title,
      p.solo and "  🙌" or "")
    table.insert(items, line)
    by_line[line] = p
  end
  local function choose(line, start)
    local p = line and by_line[line]
    if not p then return end
    M.open(p.lc)
    if start and p.ready then M.start(p.lc) end
  end
  local ok, fzf = pcall(require, "fzf-lua")
  if ok then
    fzf.fzf_exec(items, {
      prompt = "neet> ",
      fzf_opts = { ["--no-sort"] = true, ["--header"] = "enter: open · ctrl-s: open + start timer" },
      actions = {
        ["default"] = function(sel) choose(sel and sel[1]) end,
        ["ctrl-s"] = function(sel) choose(sel and sel[1], true) end,
      },
    })
  else
    vim.ui.select(items, { prompt = "neet" }, choose)
  end
end

-- Run a neet command in a terminal split at the bottom, so colours,
-- prints and the celebration animations all work. Refreshes the panel after.
local term = { win = nil, job = nil }

function M.term(args, opts)
  opts = opts or {}
  vim.cmd("silent! wall")
  local cmd = { M.config.cmd }
  vim.list_extend(cmd, args)
  local from = vim.api.nvim_get_current_win()
  -- Reuse the one neet terminal window: stop its old job, swap in a fresh buffer.
  if term.job then pcall(vim.fn.jobstop, term.job) end
  local buf = vim.api.nvim_create_buf(false, true)
  if term.win and vim.api.nvim_win_is_valid(term.win) then
    vim.api.nvim_set_current_win(term.win)
    vim.api.nvim_win_set_buf(term.win, buf)
  else
    vim.cmd("botright " .. M.config.term.height .. "split")
    term.win = vim.api.nvim_get_current_win()
    vim.api.nvim_win_set_buf(term.win, buf)
    vim.wo[term.win].winfixheight = true
  end
  vim.bo[buf].bufhidden = "wipe"
  term.job = vim.fn.jobstart(cmd, {
    term = true,
    cwd = M.config.root,
    on_exit = function()
      vim.schedule(function() M.refresh() end)
    end,
  })
  vim.keymap.set("n", "q", function()
    if term.win and vim.api.nvim_win_is_valid(term.win) then vim.api.nvim_win_close(term.win, true) end
    term.win = nil
  end, { buffer = buf, nowait = true })
  if opts.stay then vim.cmd("startinsert")
  elseif vim.api.nvim_win_is_valid(from) and from ~= term.win then vim.api.nvim_set_current_win(from) end
end

local function need_lc()
  local lc = M.current_lc()
  if not lc then notify("Open a problem first (:Neet list)", vim.log.levels.WARN) end
  return lc
end

-- Run the code in the current buffer (or the problem's Python) on the examples.
function M.run(extra)
  local lc = need_lc(); if not lc then return end
  local lang = M.lang_of_buf(0)
  local which = (lang and lang ~= "notes") and lang or "python"
  local args = { "run", tostring(lc), which }
  vim.list_extend(args, extra or {})
  M.term(args)
end

-- Grade: the stage for the current buffer, or everything with all=true.
function M.grade(all, extra)
  local lc = need_lc(); if not lc then return end
  local args = { "grade", tostring(lc) }
  if not all then
    local lang = M.lang_of_buf(0)
    local stage = ({ brute = "brute", python = "optimal", java = "java", rust = "rust", cpp = "cpp", notes = "notes" })[lang]
    if stage then table.insert(args, stage) end
  end
  vim.list_extend(args, extra or {})
  M.term(args)
end

function M.hint(extra)
  local lc = need_lc(); if not lc then return end
  local args = { "hint", tostring(lc) }
  vim.list_extend(args, extra or {})
  M.term(args)
end

-- Start the speedrun timer. Shows the same card `neet start` prints, in the
-- bottom terminal, and the panel picks up the timer when it finishes.
function M.start(lc)
  lc = lc or need_lc(); if not lc then return end
  M.term({ "start", tostring(lc) })
end

---------------------------------------------------------------- :Neet

function M.command(args)
  if not M.did_setup and vim.g.neet_config then M.setup(vim.g.neet_config) end
  local sub = args[1]
  local rest = vim.list_slice(args, 2)
  if not sub or sub == "list" then return M.pick() end
  if sub:match("^%d+$") then return M.open(tonumber(sub), rest[1]) end
  if sub == "open" then return rest[1] and M.open(tonumber(rest[1]) or rest[1], rest[2]) or M.pick() end
  if sub == "next" then return M.next() end
  if sub == "panel" then
    if not panel.state.problem and M.current_lc() then M.refresh(M.current_lc()) end
    return panel.toggle(M.config)
  end
  if sub == "run" then return M.run(rest) end
  if sub == "grade" then return M.grade(rest[1] == "all", rest[1] == "all" and vim.list_slice(rest, 2) or rest) end
  if sub == "hint" then return M.hint(rest) end
  if sub == "start" then return M.start() end
  if sub == "file" then return M.file(rest[1] or "python") end
  if sub == "refresh" then return M.refresh(M.current_lc()) end
  notify("Unknown :Neet " .. sub, vim.log.levels.ERROR)
end

---------------------------------------------------------------- setup

local function highlights()
  local set = function(n, v) vim.api.nvim_set_hl(0, n, vim.tbl_extend("keep", v, { default = true })) end
  set("NeetTab", { link = "TabLine" })
  set("NeetTabActive", { link = "TabLineSel" })
  set("NeetTabFill", { link = "TabLineFill" })
  set("NeetDone", { fg = "#00ff9f", bold = true })
  set("NeetTodo", { link = "Comment" })
  set("NeetEasy", { fg = "#00ff9f", bold = true })
  set("NeetMedium", { fg = "#f9f002", bold = true })
  set("NeetHard", { fg = "#ff2a6d", bold = true })
  set("NeetSolo", { fg = "#ff2a6d", bold = true })
  set("NeetXP", { fg = "#05d9e8" })
end

function M.setup(opts)
  M.did_setup = true
  M.config = vim.tbl_deep_extend("force", vim.deepcopy(defaults), opts or {})
  local c = M.config
  c.root = vim.fs.normalize(vim.fn.expand(c.root))
  c.cmd = c.cmd or (c.root .. "/bin/neet")
  highlights()
  vim.api.nvim_create_autocmd("ColorScheme", { callback = highlights })

  -- Opening any problem file points the panel at that problem.
  vim.api.nvim_create_autocmd("BufEnter", {
    pattern = c.root .. "/problems/*",
    callback = function(ev)
      local lc = M.problem_of_buf(ev.buf)
      if lc and (not panel.state.problem or panel.state.problem.lc ~= lc) then
        vim.schedule(function() M.refresh(lc) end)
      end
    end,
  })

  if c.prefix then
    local P = c.prefix
    local function map(k, fn, desc) vim.keymap.set("n", P .. k, fn, { desc = "neet: " .. desc }) end
    map("p", M.pick, "Pick a problem")
    map("n", M.next, "Next problem")
    map("t", function() M.command({ "panel" }) end, "Toggle panel")
    map("r", function() M.run() end, "Run this file on the examples")
    map("g", function() M.grade(false) end, "Grade this file's stage")
    map("G", function() M.grade(true) end, "Grade every stage")
    map("h", function() M.hint() end, "Hint")
    map("s", M.start, "Start speedrun timer")
    map("b", function() M.file("brute") end, "Go to brute.py")
    map("o", function() M.file("python") end, "Go to solution.py (optimal)")
    map("j", function() M.file("java") end, "Go to Java")
    map("R", function() M.file("rust") end, "Go to Rust")
    map("c", function() M.file("cpp") end, "Go to C++")
    map("m", function() M.file("notes") end, "Go to notes.md")
    local ok, wk = pcall(require, "which-key")
    if ok and wk.add then wk.add({ { P, group = "neet" } }) end
  end

  require("neet.docs").setup()
end

return M
