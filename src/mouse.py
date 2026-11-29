from dataclasses import dataclass, field

from evdev import InputDevice

from swipe_button import SwipeButton


@dataclass
class Mouse:
    name: str
    input_device: InputDevice
    swipe_buttons: list[SwipeButton] = field(default_factory=list)
