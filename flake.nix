{
  description = "Swipe gestures support for mouse buttons";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      overlays.default = final: prev: {
        mouse-swipe = self.packages.${prev.stdenv.hostPlatform.system}.default;
      };

      nixosModules.default = import ./nix/nixos-module.nix { inherit self; };

      packages = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
          python = pkgs.python314.withPackages (ps: [
            ps.evdev
            ps.systemd-python
          ]);
        in
        {
          default = pkgs.stdenvNoCC.mkDerivation {
            pname = "mouse-swipe";
            version = "1.1.1";
            src = self;

            nativeBuildInputs = [ pkgs.makeWrapper ];

            installPhase = ''
              runHook preInstall

              mkdir -p $out/share/mouse-swipe $out/bin
              cp -r $src/src/. $out/share/mouse-swipe/

              makeWrapper ${python}/bin/python \
                $out/bin/mouse-swipe \
                --add-flags "$out/share/mouse-swipe/main.py"

              makeWrapper ${python}/bin/python \
                $out/bin/mouse-swipe-evtest \
                --add-flags "-m evdev.evtest"

              runHook postInstall
            '';

            meta = {
              description = "Swipe gestures support for mouse buttons";
              homepage = "https://github.com/salem-karim/mouse-swipe";
              license = pkgs.lib.licenses.mit;
              platforms = pkgs.lib.platforms.linux;
              mainProgram = "mouse-swipe";
            };
          };
        }
      );
    };
}
