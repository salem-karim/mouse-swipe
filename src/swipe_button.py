class SwipeButton:
    def __init__(self, button: str):
        self.button: str = button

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
