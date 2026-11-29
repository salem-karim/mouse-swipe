import configparser

from swipe_button import SwipeButton


def _get_array(string: str | None, separator="+"):
    if string:
        return list(map(str.strip, string.split(separator)))
    else:
        return []


def read_config_file():
    swipe_buttons: list[SwipeButton] = []
    devices: set[str] = set()

    config = configparser.ConfigParser()
    config.read("/etc/mouse-swipe.conf")

    if config.has_section("general"):
        devices.update(_get_array(config["general"].get("devices"), separator=","))

    for button in config.sections():
        if not (button.startswith("BTN_")):
            continue
        buttons: frozenset[str] = button.split("+")
        if len(buttons) > 2:
            raise ValueError(f"Only 1 or 2 buttons are supported: {button}")
        swipe_button = SwipeButton(buttons)
        click = _get_array(config[button].get("click"))
        swipe_button.click = click if (len(click) > 0) else [button]
        swipe_button.freeze = config[button].getboolean("freeze", False)
        swipe_button.scroll = config[button].getboolean("scroll", False)
        swipe_button.delta = abs(config[button].getint("delta", 10))
        if not swipe_button.scroll:
            swipe_button.swipe_left = _get_array(config[button].get("swipe_left"))
            swipe_button.swipe_right = _get_array(config[button].get("swipe_right"))
            swipe_button.swipe_up = _get_array(config[button].get("swipe_up"))
            swipe_button.swipe_down = _get_array(config[button].get("swipe_down"))

        swipe_buttons.append(swipe_button)

    return swipe_buttons, devices
