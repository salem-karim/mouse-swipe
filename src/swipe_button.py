from dataclasses import dataclass, field

from evdev import ecodes


@dataclass(slots=True, eq=False)
class SwipeButton:
    buttons: frozenset[str]

    codes: frozenset[int] = field(init=False)

    freeze: bool = False
    scroll: bool = False
    moved: bool = False

    swipe_right: list[str] = field(default_factory=list)
    swipe_left: list[str] = field(default_factory=list)
    swipe_up: list[str] = field(default_factory=list)
    swipe_down: list[str] = field(default_factory=list)
    click: list[str] = field(default_factory=list)

    pressed: int = 0
    deltaX: int = 0
    deltaY: int = 0
    delta: int = 0

    def __post_init__(self):
        self.codes = frozenset(_get_button_code(button) for button in self.buttons)


def _get_button_code(name: str) -> int:
    """'BTN_MIDDLE' or 'BTN_280' -> numeric code"""
    if name.startswith("BTN_") and name[4:].isdigit():
        return int(name[4:])
    return ecodes.ecodes[name]
