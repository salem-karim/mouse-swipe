from evdev import ecodes

from virtual_device import (
    emulate_event,
    emulate_key_press,
)


async def handle_mouse_events(mouse, virtual_device):
    async for event in mouse.input_device.async_read_loop():
        should_forward = True

        # By default, REL_WHEEL and REL_WHEEL_HI_RES are sent together in one sync.
        # Avoids emulating these two events separately causing duplicated (jumpy) scrolling.
        # Emulate REL_WHEEL_HI_RES properly on emulate_event instead.
        if event.code == ecodes.REL_WHEEL_HI_RES or event.code == ecodes.REL_HWHEEL_HI_RES:
            should_forward = False
        elif event.type == ecodes.EV_REL:  # mouse movement or mouse wheel
            for swipe_button in mouse.swipe_buttons:
                if swipe_button.pressed:
                    if swipe_button.freeze:
                        should_forward = False

                    if event.code == ecodes.REL_X:
                        swipe_button.deltaX += event.value

                        if abs(swipe_button.deltaX) > swipe_button.delta and not (
                            swipe_button.moved
                        ):
                            swipe_button.moved = True

                        if swipe_button.scroll and swipe_button.moved:
                            emulate_event(
                                ecodes.EV_REL,
                                ecodes.REL_HWHEEL,
                                1 if event.value > 0 else -1,
                                virtual_device,
                            )
                    elif event.code == ecodes.REL_Y:
                        swipe_button.deltaY += event.value

                        if abs(swipe_button.deltaY) > swipe_button.delta and not (
                            swipe_button.moved
                        ):
                            swipe_button.moved = True

                        if swipe_button.scroll and swipe_button.moved:
                            emulate_event(
                                ecodes.EV_REL,
                                ecodes.REL_WHEEL,
                                -1 if event.value > 0 else 1,
                                virtual_device,
                            )
        elif event.type == ecodes.EV_KEY:
            for swipe_button in mouse.swipe_buttons:
                if event.code == get_button_code(swipe_button.button):
                    should_forward = False
                    swipe_button.pressed = event.value

                    if not (swipe_button.pressed):
                        if not (swipe_button.moved):
                            emulate_key_press(swipe_button.click, virtual_device)
                        elif not (swipe_button.scroll):
                            if abs(swipe_button.deltaX) > abs(swipe_button.deltaY):
                                emulate_key_press(
                                    swipe_button.swipe_right
                                    if swipe_button.deltaX > 0
                                    else swipe_button.swipe_left,
                                    virtual_device,
                                )
                            else:
                                emulate_key_press(
                                    swipe_button.swipe_down
                                    if swipe_button.deltaY > 0
                                    else swipe_button.swipe_up,
                                    virtual_device,
                                )

                        swipe_button.deltaX = 0
                        swipe_button.deltaY = 0
                        swipe_button.moved = False

        if should_forward:
            emulate_event(event.type, event.code, event.value, virtual_device)


def get_button_code(button_name):
    """Get button code from button name (e.g., 'BTN_MIDDLE' or 'BTN_280')"""
    if button_name.startswith("BTN_") and button_name[4:].isdigit():
        # Extract numeric code from BTN_XXX format (e.g., BTN_280 -> 280)
        return int(button_name[4:])
    else:
        # Use ecodes mapping for named buttons
        return ecodes.ecodes[button_name]
