-- Talks to the `neet` CLI. Every call uses `--json`, which prints exactly one
-- object: {"ok": true, "api": 1, "data": ...} or {"ok": false, "error": "..."}.
local M = {}

local function decode(res)
  local out = res.stdout or ""
  local line = out:match("[^\n]*{.*}") or out
  local ok, obj = pcall(vim.json.decode, line, { luanil = { object = true, array = true } })
  if not ok or type(obj) ~= "table" then
    return nil, "neet: couldn't read its output.\n" .. out .. (res.stderr or "")
  end
  if not obj.ok then return nil, obj.error end
  return obj.data
end

function M.call(cfg, args)
  local cmd = { cfg.cmd }
  vim.list_extend(cmd, args)
  table.insert(cmd, "--json")
  local ok, res = pcall(function() return vim.system(cmd, { text = true, cwd = cfg.root }):wait() end)
  if not ok then return nil, "neet: can't run " .. cfg.cmd .. " (" .. tostring(res) .. ")" end
  return decode(res)
end

function M.list(cfg) return M.call(cfg, { "list" }) end
function M.show(cfg, lc) return M.call(cfg, { "show", tostring(lc) }) end

return M
