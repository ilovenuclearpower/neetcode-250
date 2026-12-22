-- Loaded automatically when this folder is on the runtimepath.
-- Real setup happens in require("neet").setup(). If you never call it but
-- vim.g.neet_config is set (the home-manager module does that), setup runs
-- by itself once startup finishes, after your init.lua has set <leader>.
if vim.g.loaded_neet then return end
vim.g.loaded_neet = true

vim.api.nvim_create_user_command("Neet", function(o)
  require("neet").command(o.fargs)
end, {
  nargs = "*",
  complete = function(arglead, line)
    local subs = { "open", "list", "next", "panel", "run", "grade", "hint", "start", "file", "refresh" }
    return vim.tbl_filter(function(s) return s:find("^" .. vim.pesc(arglead)) end, subs)
  end,
  desc = "NeetCode practice: :Neet [open <id>|list|next|panel|run|grade|hint|start|file <lang>]",
})

local function auto_setup()
  local neet = require("neet")
  if vim.g.neet_config and not neet.did_setup then neet.setup(vim.g.neet_config) end
end
if vim.v.vim_did_enter == 1 then
  auto_setup()
else
  vim.api.nvim_create_autocmd("VimEnter", { once = true, callback = auto_setup })
end
