-- The "Docs" panel tab: offline language docs via `neet docs <lang> <name> --json`.
-- No network, no AI. Java Javadoc comes from the JDK's src.zip, Rust from the
-- std sources, C++ from cppreference-doc, Python from pydoc.
--
--   :NeetDocs Deque.pollFirst          language from the current buffer
--   :NeetDocs rust VecDeque::pop_front
--   <leader>nd                         prompt, prefilled with the word under the cursor
local panel = require("neet.panel")

local M = {}

local LANGS = { java = true, python = true, rust = true, cpp = true }
M.state = { lang = nil, query = nil, result = nil, error = nil, loading = false, history = {} }

-- Which docs a buffer wants: by filetype, then by the neet file it is.
local FT = { java = "java", python = "python", rust = "rust", cpp = "cpp", c = "cpp" }
function M.lang_for_buf(buf)
  local ft = vim.bo[buf or 0].filetype
  if FT[ft] then return FT[ft] end
  local l = require("neet").lang_of_buf(buf or 0)
  if l == "brute" then return "python" end
  if l and LANGS[l] then return l end
  return "python"
end

-- The name under the cursor, keeping the dots and colons that make it a lookup:
-- `Deque.pollFirst`, `std::vector::push_back`, `heapq.heappush`.
function M.word_under_cursor()
  local line = vim.api.nvim_get_current_line()
  local col = vim.api.nvim_win_get_cursor(0)[2] + 1
  local s, e = col, col
  local ok = function(c) return c:match("[%w_%.:]") ~= nil end
  if not ok(line:sub(col, col)) then return vim.fn.expand("<cword>") end
  while s > 1 and ok(line:sub(s - 1, s - 1)) do s = s - 1 end
  while e < #line and ok(line:sub(e + 1, e + 1)) do e = e + 1 end
  return (line:sub(s, e):gsub("^[.:]+", ""):gsub("[.:]+$", ""))
end

local function render(_, _)
  local st = M.state
  local lines, marks = {}, {}
  local function add(l) table.insert(lines, l) end
  if st.loading then
    add(("# Docs: %s %s"):format(st.lang, st.query))
    add("")
    add("Looking it up…")
    return lines
  end
  if st.error then
    add(("# Docs: %s %s"):format(st.lang or "", st.query or ""))
    add("")
    for l in (st.error .. "\n"):gmatch("(.-)\n") do add(l) end
    return lines
  end
  if not st.result then
    add("# Docs")
    add("")
    add("Offline docs for Java, Python, Rust and C++. No network, no AI.")
    add("")
    add("- `<leader>nd` looks up the name under the cursor")
    add("- `:NeetDocs Deque.pollFirst` (language from the current file)")
    add("- `:NeetDocs rust VecDeque::pop_front`")
    add("- `:NeetDocs cpp vector::push_back`, `:NeetDocs python heapq`")
    add("")
    add("In this tab: `K` on a name looks it up, `<BS>` goes back.")
    return lines
  end
  local r = st.result
  for l in (r.text .. "\n"):gmatch("(.-)\n") do add(l) end
  if r.also and #r.also > 0 then
    add("")
    add("Also: " .. table.concat(r.also, ", "))
  end
  add("")
  add("Source: " .. r.source)
  marks[1] = { line = #lines - 1, col = 0, end_col = #lines[#lines], hl = "Comment" }
  return lines, marks
end

function M.lookup(lang, query, opts)
  opts = opts or {}
  local neet = require("neet")
  local cfg = neet.config
  if not query or query == "" then return end
  if M.state.result and not opts.no_history then
    table.insert(M.state.history, { lang = M.state.lang, query = M.state.query, result = M.state.result })
  end
  M.state.lang, M.state.query = lang, query
  M.state.result, M.state.error, M.state.loading = nil, nil, true
  if not panel.is_open() then panel.open(cfg) end
  panel.select("docs")
  vim.system({ cfg.cmd, "docs", lang, query, "--json" }, { text = true, cwd = cfg.root }, function(res)
    vim.schedule(function()
      if M.state.query ~= query or M.state.lang ~= lang then return end -- a newer lookup won
      M.state.loading = false
      local out = res.stdout or ""
      local ok, obj = pcall(vim.json.decode, out:match("[^\n]*{.*}") or out, { luanil = { object = true, array = true } })
      if not ok or type(obj) ~= "table" then
        M.state.error = "neet docs: couldn't read its output.\n" .. out .. (res.stderr or "")
      elseif not obj.ok then
        M.state.error = obj.error
      else
        M.state.result = obj.data
      end
      if panel.state.tab == "docs" then panel.render(cfg) end
    end)
  end)
end

function M.back()
  local prev = table.remove(M.state.history)
  if not prev then return end
  M.state.lang, M.state.query, M.state.result, M.state.error = prev.lang, prev.query, prev.result, nil
  panel.render(require("neet").config)
end

-- :NeetDocs [lang] name
function M.command(args)
  local lang, query
  if #args >= 2 and LANGS[args[1]] then
    lang, query = args[1], table.concat(vim.list_slice(args, 2), " ")
  else
    lang, query = M.lang_for_buf(0), table.concat(args, " ")
  end
  if query == "" then return M.prompt() end
  M.lookup(lang, query)
end

function M.prompt()
  local lang = M.lang_for_buf(0)
  vim.ui.input({ prompt = ("Docs (%s): "):format(lang), default = M.word_under_cursor() }, function(q)
    if not q or q == "" then return end
    local first, rest = q:match("^(%S+)%s+(.+)$")
    if first and LANGS[first] then lang, q = first, rest end
    M.lookup(lang, q)
  end)
end

function M.setup()
  panel.register_tab({ id = "docs", title = "Docs", render = render })
  vim.api.nvim_create_user_command("NeetDocs", function(o) M.command(o.fargs) end, {
    nargs = "*",
    desc = "neet: offline docs (java, python, rust, cpp)",
    complete = function(_, line)
      if #vim.split(line, "%s+", { trimempty = true }) <= 1 then return vim.tbl_keys(LANGS) end
      return {}
    end,
  })
  -- In the panel, K looks up the name under the cursor (same language), <BS> goes back.
  vim.api.nvim_create_autocmd("BufEnter", {
    pattern = "neet://panel",
    callback = function(ev)
      vim.keymap.set("n", "K", function()
        if panel.state.tab ~= "docs" then return end
        M.lookup(M.state.lang or "python", M.word_under_cursor())
      end, { buffer = ev.buf, desc = "neet: look up docs" })
      vim.keymap.set("n", "<BS>", function()
        if panel.state.tab == "docs" then M.back() end
      end, { buffer = ev.buf, desc = "neet: docs back" })
    end,
  })
  local P = require("neet").config.prefix
  if P then
    vim.keymap.set("n", P .. "d", M.prompt, { desc = "neet: Docs lookup" })
  end
end

return M
