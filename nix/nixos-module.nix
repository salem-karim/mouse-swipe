{ self }:
{
  config,
  lib,
  pkgs,
  ...
}:

let
  cfg = config.services.mouse-swipe;
  defaultPackage = self.packages.${pkgs.stdenv.hostPlatform.system}.default;
in
{
  options.services.mouse-swipe = {
    enable = lib.mkEnableOption "mouse-swipe";

    package = lib.mkOption {
      type = lib.types.package;
      default = defaultPackage;
      defaultText = lib.literalExpression "self.packages.\${pkgs.stdenv.hostPlatform.system}.default";
      description = "The mouse-swipe package.";
    };

    configPath = lib.mkOption {
      type = lib.types.path;
      default = self.outPath + "/data/mouse-swipe.conf";
      description = "Path to the mouse-swipe configuration file.";
    };
  };

  config = lib.mkIf cfg.enable {
    environment.etc."mouse-swipe.conf".source = cfg.configPath;
    environment.systemPackages = [ cfg.package ];

    systemd.services.mouse-swipe = {
      description = "Swipe gestures support for mouse buttons";

      wantedBy = [ "graphical.target" ];
      after = [ "graphical.target" ];

      serviceConfig = {
        ExecStart = "${cfg.package}/bin/mouse-swipe";
        Restart = "on-failure";
        RestartSec = "5s";

        User = "root";
        RuntimeDirectory = "mouse-swipe";
        UMask = "0077";

        DeviceAllow = [
          "/dev/uinput rw"
          "char-input rw"
        ];

        NoNewPrivileges = true;
        ProtectSystem = "strict";
        ProtectHome = "read-only";
        PrivateTmp = true;
        ProtectKernelTunables = true;
        ProtectKernelModules = true;
        ProtectControlGroups = true;
        RestrictSUIDSGID = true;
      };
    };
  };
}
