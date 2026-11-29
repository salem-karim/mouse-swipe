from evdev import ecodes


class SwipeButton:
    def __init__(self, buttons: frozenset[str]):
        self.buttons: frozenset[str] = buttons
        self.codes: frozenset[int] = frozenset(_get_button_code(button) for button in buttons)

        self.freeze: bool = False
        self.scroll: bool = False
        self.moved: bool = False

        self.swipe_right: list[str] = []
        self.swipe_left: list[str] = []
        self.swipe_up: list[str] = []
        self.swipe_down: list[str] = []
        self.click: list[str] = []

        self.pressed: int = 0
        self.deltaX: int = 0
        self.deltaY: int = 0
        self.delta: int = 0


def _get_button_code(name: str) -> int:
    """'BTN_MIDDLE' or 'BTN_280' -> numeric code"""
    if name.startswith("BTN_") and name[4:].isdigit():
        return int(name[4:])
    return ecodes.ecodes[name]
