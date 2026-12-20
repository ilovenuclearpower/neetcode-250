-- The side panel: a scratch buffer with tabs along the top (winbar).
-- Built-in tab: "problem" (title card + README). Other tabs register with
--   require("neet.panel").register_tab({ id = "docs", title = "Docs", render = fn, keys = {...} })
-- where render(problem, cfg) returns a list of lines (markdown) and
-- optionally a second value: a table of { line = n (0-based), col = c, end_col = e, hl = "Group" }.
local M = {}

M.tabs = {}        -- ordered list of tab specs
M.state = { buf = nil, win = nil, tab = "problem", problem = nil }

function M.register_tab(spec)
  assert(spec.id and spec.title and spec.render, "register_tab needs id, title, render")
  for i, t in ipairs(M.tabs) do
    if t.id == spec.id then M.tabs[i] = spec; return end
  end
  table.insert(M.tabs, spec)
end

local ns = vim.api.nvim_create_namespace("neet_panel")

local function winbar()
  local parts = {}
  for i, t in ipairs(M.tabs) do
    local hl = (t.id == M.state.tab) and "%#NeetTabActive#" or "%#NeetTab#"
    table.insert(parts, hl .. " " .. i .. " " .. t.title .. " ")
  end
  return table.concat(parts, "%#NeetTabFill# ") .. "%#NeetTabFill#"
end

local function ensure_buf(cfg)
  local b = M.state.buf
  if b and vim.api.nvim_buf_is_valid(b) then return b end
  b = vim.api.nvim_create_buf(false, true)
  vim.api.nvim_buf_set_name(b, "neet://panel")
  vim.bo[b].buftype = "nofile"
  vim.bo[b].bufhidden = "hide"
  vim.bo[b].swapfile = false
  vim.bo[b].filetype = "markdown"
  local function map(lhs, fn, desc) vim.keymap.set("n", lhs, fn, { buffer = b, desc = desc, nowait = true }) end
  map("<Tab>", function() M.cycle(1) end, "Next panel tab")
  map("<S-Tab>", function() M.cycle(-1) end, "Previous panel tab")
  for i = 1, 9 do
    map(tostring(i), function() if M.tabs[i] then M.select(M.tabs[i].id) end end, "Panel tab " .. i)
  end
  map("q", function() M.close() end, "Close panel")
  map("R", function() require("neet").refresh() end, "Refresh")
  M.state.buf = b
  return b
end

function M.is_open()
  return M.state.win and vim.api.nvim_win_is_valid(M.state.win)
end

function M.open(cfg)
  local b = ensure_buf(cfg)
  if not M.is_open() then
    local cur = vim.api.nvim_get_current_win()
    vim.cmd((cfg.panel.side == "right" and "botright" or "topleft") .. " vertical " .. cfg.panel.width .. "split")
    M.state.win = vim.api.nvim_get_current_win()
    vim.api.nvim_win_set_buf(M.state.win, b)
    local wo = vim.wo[M.state.win]
    wo.number, wo.relativenumber, wo.signcolumn = false, false, "no"
    wo.wrap, wo.linebreak, wo.winfixwidth = true, true, true
    wo.conceallevel = 2
    vim.api.nvim_set_current_win(cur)
  end
  M.render(cfg)
end

function M.close()
  if M.is_open() then vim.api.nvim_win_close(M.state.win, false) end
  M.state.win = nil
end

function M.toggle(cfg)
  if M.is_open() then M.close() else M.open(cfg) end
end

function M.select(id)
  M.state.tab = id
  M.render(require("neet").config)
end

function M.cycle(d)
  local n = #M.tabs
  for i, t in ipairs(M.tabs) do
    if t.id == M.state.tab then M.select(M.tabs[((i - 1 + d) % n) + 1].id); return end
  end
end

function M.render(cfg)
  local b = ensure_buf(cfg)
  local tab
  for _, t in ipairs(M.tabs) do if t.id == M.state.tab then tab = t end end
  tab = tab or M.tabs[1]
  M.state.tab = tab.id
  local ok, lines, marks = pcall(tab.render, M.state.problem, cfg)
  if not ok then lines, marks = { "neet panel error:", "", tostring(lines) }, nil end
  vim.bo[b].modifiable = true
  vim.api.nvim_buf_set_lines(b, 0, -1, false, lines or {})
  vim.bo[b].modifiable = false
  vim.api.nvim_buf_clear_namespace(b, ns, 0, -1)
  for _, m in ipairs(marks or {}) do
    pcall(vim.api.nvim_buf_set_extmark, b, ns, m.line, m.col, { end_col = m.end_col, hl_group = m.hl })
  end
  if M.is_open() then
    vim.wo[M.state.win].winbar = winbar()
    vim.api.nvim_win_set_cursor(M.state.win, { 1, 0 })
  end
end

return M
