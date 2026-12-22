# neet on any Linux box with home-manager (Amazon Linux 2 and friends)

The flake ships a home-manager module. It installs `neet`, every toolchain
it needs (Python + rich, JDK 21, Rust, GCC with AddressSanitizer), the
language servers, and the neet.nvim plugin. Your practice repo stays a plain
git clone at `~/neetcode-250`, because that's where your solutions live.

Nothing comes from the host's own packages, which matters on AL2: its
gcc 7 can't build C++20, and its Python and Java are too old.

## 1. Nix on AL2 (once)

```sh
sh <(curl -L https://nixos.org/nix/install) --daemon
# then open a new shell, and enable flakes:
echo 'experimental-features = nix-command flakes' | sudo tee -a /etc/nix/nix.conf
sudo systemctl restart nix-daemon
```

If you already run home-manager there, skip to step 3.

## 2. A home-manager flake (if you don't have one)

`~/.config/home-manager/flake.nix`:

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
    home-manager = { url = "github:nix-community/home-manager/release-26.11"; inputs.nixpkgs.follows = "nixpkgs"; };
    neet = { url = "git+ssh://git@github.com/ilovenuclearpower/neetcode-250"; inputs.nixpkgs.follows = "nixpkgs"; };
  };
  outputs = { nixpkgs, home-manager, neet, ... }: {
    homeConfigurations."ec2-user" = home-manager.lib.homeManagerConfiguration {
      pkgs = nixpkgs.legacyPackages.x86_64-linux;   # aarch64-linux on Graviton
      modules = [ neet.homeManagerModules.default ./home.nix ];
    };
  };
}
```

First run: `nix run home-manager/release-26.11 -- switch --flake ~/.config/home-manager#ec2-user`.
After that: `home-manager switch --flake ~/.config/home-manager#ec2-user`.

## 3. Turn it on

In `home.nix` (or wherever your config lives):

```nix
programs.neet = {
  enable = true;
  # Clone the practice repo on first switch if ~/neetcode-250 is missing:
  repo = "git@github.com:ilovenuclearpower/neetcode-250.git";
  # Optional, passed to require("neet").setup():
  # neovim.settings = { prefix = "<leader>n"; panel = { side = "right"; width = 70; }; };
};
```

That's it. The plugin is added to `programs.neovim` and, if you use it,
`programs.nixvim`, and it sets itself up. No Lua in your config.

## Options

| option | default | |
|---|---|---|
| `enable` | `false` | |
| `root` | `~/neetcode-250` | where the checkout lives (`NEET_ROOT` overrides at runtime) |
| `repo` | `null` | clone this into `root` on switch if it's missing; never touches an existing checkout |
| `languageServers` | `true` | pyright, jdtls, rust-analyzer, clangd on PATH for your LSP config |
| `neovim.enable` | `true` | add neet.nvim to programs.neovim / programs.nixvim |
| `neovim.settings` | `{}` | see `nvim/README.md` |

## The repo is private

Nix has to fetch it. Pick one:

- **SSH (above):** `git+ssh://git@github.com/...` uses the box's SSH key,
  which must be on your GitHub account. Run home-manager as your user, not root.
- **Token:** use `github:ilovenuclearpower/neetcode-250` as the URL and add
  `access-tokens = github.com=<fine-grained read-only token>` to
  `~/.config/nix/nix.conf`.

## Updating

- Harness, plugin, problems: `cd ~/neetcode-250 && git pull`. The CLI runs from
  your checkout, so that's immediate.
- Plugin and toolchains from the flake: `nix flake update neet` in your
  home-manager flake, then `home-manager switch`.

## Checking it works

```sh
neet            # dashboard
nvim            # then <leader>np to pick a problem
neet grade 9004 cpp
```

If `neet` says there's no practice repo, clone it to `~/neetcode-250` or
set `programs.neet.root`.

## AI tools on this box

`AGENTS.md` at the repo root tells coding agents to coach, not solve. If
your tool reads `CLAUDE.md` instead, add a `CLAUDE.md` containing `@AGENTS.md`.
