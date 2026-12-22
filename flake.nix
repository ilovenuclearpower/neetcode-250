{
  description = "NeetCode 250 practice harness: Python first, then Rust, Java and C++";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
      pkgsFor = pkgs: import ./nix/package.nix { inherit pkgs; src = self; };
    in
    {
      # home-manager: `programs.neet.enable = true;` installs neet, its
      # toolchains and the nvim plugin. See docs/home-manager.md.
      homeManagerModules.default = import ./nix/hm-module.nix self;
      homeManagerModules.neet = self.homeManagerModules.default;

      packages = forAll (pkgs:
        let p = pkgsFor pkgs; in {
          neet = p.neet;                 # expects the repo at $NEET_ROOT or ~/neetcode-250
          neet-nvim = p.neetNvim { };
          default = p.neet;
        });

      # Everything `neet` needs, pinned, for working inside the repo.
      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          packages = (pkgsFor pkgs).toolchain ++ (pkgsFor pkgs).languageServers ++ (with pkgs; [
            clippy
            rustfmt
            gdb
            cppreference-doc   # offline C++ docs for `neet docs cpp`
          ]);
          # Where `neet docs` finds the Rust std sources and cppreference.
          RUST_SRC_PATH = "${pkgs.rustPlatform.rustLibSrc}";
          CPPREFERENCE_DIR = "${pkgs.cppreference-doc}/share/cppreference/doc/html";
          shellHook = ''
            export PATH="$PWD/bin:$PATH"
          '';
        };
      });
    };
}
