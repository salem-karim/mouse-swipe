from collections.abc import AsyncIterator
from dataclasses import dataclass, field

from evdev import InputEvent, UInput, ecodes

from mouse import Mouse
from swipe_button import SwipeButton
from virtual_device import emulate_event, emulate_key_press


@dataclass
class GestureState:
    held: set[int]
    pending: set[int]
    ignore_release: set[int]
    active_btn: SwipeButton | None = None


@dataclass
class ButtonMaps:
    solo: dict[int, SwipeButton] = field(default_factory=dict)
    combos: dict[frozenset[int], SwipeButton] = field(default_factory=dict)
    combo_buttons: set[int] = field(default_factory=set)

    @classmethod
    def from_mouse(cls, mouse: Mouse):
        maps = cls()

        for sb in mouse.swipe_buttons:
            if len(sb.codes) == 1:
                (code,) = sb.codes
                maps.solo[code] = sb
            elif len(sb.codes) == 2:
                maps.combos[sb.codes] = sb

        maps.combo_buttons = {code for codes in maps.combos for code in codes}

        return maps


async def handle_mouse_events(mouse: Mouse, virtual_device: UInput):
    events: AsyncIterator[InputEvent] = mouse.input_device.async_read_loop()

    button_maps = ButtonMaps.from_mouse(mouse)
    state = GestureState(held=set(), pending=set(), ignore_release=set())

    async for event in events:
        should_forward = True

        # High-resolution wheel events are handled together with regular wheel events.
        if event.code in (ecodes.REL_WHEEL_HI_RES, ecodes.REL_HWHEEL_HI_RES):
            should_forward = False

        elif event.type == ecodes.EV_REL:
            if state.active_btn:
                if state.active_btn.freeze:
                    should_forward = False

                emulate_scrolling(event, state.active_btn, virtual_device)

        elif event.type == ecodes.EV_KEY and event.value in (0, 1):
            should_forward = handle_button_event(
                event.code,
                event.value == 1,
                button_maps,
                state,
                virtual_device,
            )

        if should_forward:
            emulate_event(event.type, event.code, event.value, virtual_device)


def handle_button_event(
    code: int,
    pressed: bool,
    button_maps: ButtonMaps,
    state: GestureState,
    virtual_device: UInput,
) -> bool:
    """Process a button event and return whether it should be forwarded."""

    if pressed:
        state.held.add(code)
        solo = button_maps.solo
        combos = button_maps.combos
        combo_buttons = button_maps.combo_buttons

        # Find a combo containing this button whose buttons are all held.
        combo_btn = None
        for codes, swipe_btn in combos.items():
            if code in codes and codes == state.held:
                combo_btn = swipe_btn
                break

        # Activate the combo if one matches.
        # A combo can replace an active solo gesture, but not another combo.
        if combo_btn and (state.active_btn is None or len(state.active_btn.codes) == 1):
            state.pending -= combo_btn.codes
            state.active_btn = combo_btn
            reset(combo_btn)
            return False

        # Activate a solo gesture if no other gesture is active.
        elif code in solo and state.active_btn is None:
            state.active_btn = solo[code]
            reset(state.active_btn)
            return False

        # Delay forwarding buttons that could be part of a combo.
        # If no combo is completed, they will be handled as normal clicks on release.
        elif code in combo_buttons and code not in solo:
            state.pending.add(code)
            return False

    else:
        state.held.discard(code)

        # Ignore releases for combo buttons that were already handled.
        if code in state.ignore_release:
            state.ignore_release.discard(code)
            return False

        # Finish the active gesture when one of its buttons is released.
        elif state.active_btn and code in state.active_btn.codes:
            # Suppress releases of other combo buttons still physically held.
            state.ignore_release.update(state.active_btn.codes & state.held)

            finish_action(state.active_btn, virtual_device)
            state.active_btn = None
            return False

        # Forward delayed buttons as normal clicks if no combo was activated.
        elif code in state.pending:
            state.pending.discard(code)
            emulate_event(ecodes.EV_KEY, code, 1, virtual_device)
            emulate_event(ecodes.EV_KEY, code, 0, virtual_device)
            return False

    return True


def reset(sb: SwipeButton):
    sb.deltaX = 0
    sb.deltaY = 0
    sb.moved = False


def emulate_scrolling(event: InputEvent, sb: SwipeButton, virtual_device: UInput):
    if event.code == ecodes.REL_X:
        sb.deltaX += event.value

        if abs(sb.deltaX) > sb.delta:
            sb.moved = True

        if sb.scroll and sb.moved:
            emulate_event(
                ecodes.EV_REL,
                ecodes.REL_HWHEEL,
                1 if event.value > 0 else -1,
                virtual_device,
            )

    elif event.code == ecodes.REL_Y:
        sb.deltaY += event.value

        if abs(sb.deltaY) > sb.delta:
            sb.moved = True

        if sb.scroll and sb.moved:
            emulate_event(
                ecodes.EV_REL,
                ecodes.REL_WHEEL,
                -1 if event.value > 0 else 1,
                virtual_device,
            )


def finish_action(sb: SwipeButton, virtual_device: UInput):
    if not sb.moved:
        emulate_key_press(sb.click, virtual_device)

    elif not sb.scroll:
        if abs(sb.deltaX) > abs(sb.deltaY):
            emulate_key_press(
                sb.swipe_right if sb.deltaX > 0 else sb.swipe_left,
                virtual_device,
            )
        else:
            emulate_key_press(
                sb.swipe_down if sb.deltaY > 0 else sb.swipe_up,
                virtual_device,
            )

    reset(sb)
