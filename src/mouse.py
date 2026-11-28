from evdev import InputDevice

from swipe_button import SwipeButton


class Mouse:
    name = ""
    input_device: InputDevice[str]
    swipe_buttons: list[SwipeButton]

    def __init__(self, name: str, input_device: InputDevice[str], swipe_buttons: list[SwipeButton]):
        self.name = name
        self.input_device = input_device
        self.swipe_buttons = swipe_buttons
