-- Loaded automatically when this folder is on the runtimepath.
-- Real setup happens in require("neet").setup(); this only defines :Neet so
-- the command exists even before setup() is called.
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
