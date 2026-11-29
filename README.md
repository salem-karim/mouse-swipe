# mouse-swipe

Swipe gestures support for mouse buttons through [systemd](https://systemd.io/) service that intercepts and emulates input device events. Only up, down, left and right swipes are supported. You can also configure buttons to emulate vertical and horizontal scroll while they're pressed.

Since it operates at [evdev](https://en.wikipedia.org/wiki/Evdev) level, it works on [X11](https://x.org/wiki/) and [Wayland](https://wayland.freedesktop.org/).

The default configuration works fine on [Gnome](https://www.gnome.org/) desktop, activating the overview and switching workspaces through right mouse button swipes. For integration with other desktops edit the config file (/etc/mouse-swipe.conf) and restart the service (systemctl restart mouse-swipe.service).

## Dependencies

- [python-systemd](https://github.com/systemd/python-systemd/)
- [python-evdev](https://github.com/gvalkov/python-evdev)

## Installation

```shell
git clone https://github.com/tcorreabr/mouse-swipe.git && cd mouse-swipe
sudo ./install
```

### Nix

The flake provides the `mouse-swipe` and `mouse-swipe-evtest` packages, a NixOS
module, and an optional overlay. Add it as an input, import the module, and
enable the service:

```nix
inputs.mouse-swipe.url = "github:salem-karim/mouse-swipe";
```

```nix
{ inputs, ... }:
{
  imports = [ inputs.mouse-swipe.nixosModules.default ];
  services.mouse-swipe.enable = true;
}
```

Pass `inputs` to NixOS modules through `specialArgs`. The module installs the
repository's default config at `/etc/mouse-swipe.conf`; set
`services.mouse-swipe.configPath` to use a different file. The optional overlay
provides the package as `pkgs.mouse-swipe`.

```shell
nix build github:salem-karim/mouse-swipe
nix profile install github:salem-karim/mouse-swipe
```

## Uninstallation:

```shell
sudo ./uninstall
```

If you have edited the /etc/mouse-swipe.conf file, you might want to make a backup of it before uninstalling.
