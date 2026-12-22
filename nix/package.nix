# The `neet` command and the neet.nvim plugin, as Nix packages.
#
# `neet` runs the harness from your checkout (that's where your solutions
# and save file live), with every toolchain it needs on PATH, so it works
# the same on NixOS, WSL or Amazon Linux.
{ pkgs, src, root ? null }:
let
  lib = pkgs.lib;
  python = pkgs.python3.withPackages (ps: [ ps.rich ]);
  rootExpr = if root == null then ''''${NEET_ROOT:-$HOME/neetcode-250}'' else ''''${NEET_ROOT:-${root}}'';
in
rec {
  toolchain = [ python pkgs.jdk21 pkgs.cargo pkgs.rustc pkgs.gcc pkgs.git ];

  languageServers = with pkgs; [ pyright jdt-language-server rust-analyzer clang-tools ];

  neet = pkgs.writeShellApplication {
    name = "neet";
    runtimeInputs = toolchain;
    # The C++ tiers use AddressSanitizer; leak checks off (see harness/runners.py).
    text = ''
      # `neet docs` reads these; the user's own values win.
      export RUST_SRC_PATH="''${RUST_SRC_PATH:-${pkgs.rustPlatform.rustLibSrc}}"
      export CPPREFERENCE_DIR="''${CPPREFERENCE_DIR:-${pkgs.cppreference-doc}/share/cppreference/doc/html}"
      root="${rootExpr}"
      if [ ! -x "$root/bin/neet" ]; then
        echo "neet: no practice repo at $root" >&2
        echo "      clone it there, or set NEET_ROOT to where it lives." >&2
        exit 1
      fi
      exec "$root/bin/neet" "$@"
    '';
  };

  # The plugin (a normal vim plugin directory), plus a config file that makes
  # it set itself up. `settings`
  # is passed to require("neet").setup(); `cmd` points at the wrapper above
  # so nvim finds the toolchains even if your shell PATH doesn't have them.
  neetNvim = { settings ? { } }:
    let
      cfg = { cmd = "${neet}/bin/neet"; } // lib.optionalAttrs (root != null) { inherit root; } // settings;
    in
    pkgs.runCommand "neet-nvim" { } ''
      cp -r ${src + "/nvim"} $out
      chmod -R u+w $out
      cat > $out/plugin/00-neet-config.lua <<'LUA'
      -- Written by the neet Nix package. Read by plugin/neet.lua at VimEnter.
      vim.g.neet_config = vim.g.neet_config or ${lib.generators.toLua { } cfg}
      LUA
    '';
}
