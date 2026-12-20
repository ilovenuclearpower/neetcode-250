{
  description = "NeetCode 250 practice harness: Python first, then Rust, Java and C++";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      # Everything `neet` needs, pinned. Your NixOS config already installs
      # the same tools globally; this shell is for a fresh machine or for
      # when you want exactly these versions.
      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          packages = with pkgs; [
            (python3.withPackages (ps: [ ps.rich ]))
            pyright
            cargo
            rustc
            rust-analyzer
            clippy
            rustfmt
            jdk21
            jdt-language-server
            gcc
            clang-tools
            gdb
            cppreference-doc   # offline C++ docs for `neet docs cpp`
          ];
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
