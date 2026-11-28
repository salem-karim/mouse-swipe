{
  pkgs,
  ...
}:

{
  languages.python = {
    enable = true;
    package = pkgs.python314.withPackages (ps: [
      ps.evdev
      ps.systemd-python
    ]);
    venv.enable = true;
  };
}
