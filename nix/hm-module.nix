# home-manager module: programs.neet
#
#   imports = [ inputs.neet.homeManagerModules.default ];
#   programs.neet.enable = true;
#
# Works on any Linux with Nix + home-manager (NixOS, WSL, Amazon Linux 2).
# Your practice checkout stays a normal git clone (that's where solutions
# live); everything else comes from here.
# See docs/home-manager.md.
self:
{ config, lib, pkgs, options, ... }:
let
  cfg = config.programs.neet;
  inherit (lib) mkEnableOption mkOption mkIf mkMerge types;
  pkg = import ./package.nix { inherit pkgs; src = self; root = cfg.root; };
  plugin = pkg.neetNvim { settings = cfg.neovim.settings; };
  hasNixvim = options ? programs && options.programs ? nixvim;
in
{
  options.programs.neet = {
    enable = mkEnableOption "the neet NeetCode practice harness";

    root = mkOption {
      type = types.str;
      default = "${config.home.homeDirectory}/neetcode-250";
      description = "Where your neetcode-250 checkout lives. `NEET_ROOT` overrides it at runtime.";
    };

    repo = mkOption {
      type = types.nullOr types.str;
      default = null;
      example = "git@github.com:you/neetcode-250.git";
      description = "If set and `root` doesn't exist yet, clone this there on activation (failure is only a warning).";
    };

    languageServers = mkOption {
      type = types.bool;
      default = true;
      description = "Also install pyright, jdtls, rust-analyzer and clangd, for your editor's LSP setup to find.";
    };

    neovim = {
      enable = mkOption {
        type = types.bool;
        default = true;
        description = ''
          Add the neet.nvim plugin to programs.neovim and, if you use it,
          programs.nixvim. Each only takes effect when that module is
          enabled. The plugin sets itself up; no Lua needed in your config.
        '';
      };
      settings = mkOption {
        type = types.attrsOf types.anything;
        default = { };
        example = { prefix = "<leader>n"; panel = { side = "right"; width = 70; }; };
        description = "Passed to require(\"neet\").setup(). See nvim/README.md.";
      };
    };
  };

  config = mkIf cfg.enable (mkMerge ([
    {
      home.packages = [ pkg.neet ] ++ lib.optionals cfg.languageServers pkg.languageServers;
      home.sessionVariables.NEET_ROOT = cfg.root;
    }
    (mkIf (cfg.repo != null) {
      home.activation.neetClone = lib.hm.dag.entryAfter [ "writeBoundary" ] ''
        if [ ! -e ${lib.escapeShellArg cfg.root} ]; then
          run ${pkgs.git}/bin/git clone ${lib.escapeShellArg cfg.repo} ${lib.escapeShellArg cfg.root} \
            || echo "neet: couldn't clone ${cfg.repo}; clone it to ${cfg.root} yourself." >&2
        fi
      '';
    })
    # Added to both editors' plugin lists; whichever you enable uses it.
    # (Checking programs.nixvim.enable here would make nixvim recurse.)
    (mkIf cfg.neovim.enable { programs.neovim.plugins = [ plugin ]; })
  ] ++ lib.optional hasNixvim (mkIf cfg.neovim.enable {
    programs.nixvim.extraPlugins = [ plugin ];
  })));
}
