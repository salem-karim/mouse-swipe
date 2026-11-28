import logging

from evdev import InputDevice, UInput, ecodes, list_devices

logger = logging.getLogger("mouse-swipe")


class DeviceNotFoundError(Exception):
    """Raised when a required input device (mouse or keyboard) is missing."""


def create_virtual_device():
    mouse, keyboard = None, None

    input_devices = [InputDevice(path) for path in list_devices()]

    for input_device in input_devices:
        if input_device.name == "mouse-swipe-virtual-device":
            continue

        try:
            capabilities = input_device.capabilities(verbose=True)
        except OSError as e:
            logger.debug("Cannot read capabilities of %s: %s", input_device.path, e)
            continue

        keys = capabilities.get(("EV_KEY", 1), [])
        rel_axes = capabilities.get(("EV_REL", 2), [])

        if (mouse is None and ("BTN_RIGHT", 273) in keys) and (
            ("REL_X", 0) in rel_axes and ("REL_Y", 1) in rel_axes
        ):
            mouse = input_device

        if ("KEY_LEFTMETA", 125) in keys:
            keyboard = input_device

        if mouse and keyboard:
            break

    if not mouse:
        raise DeviceNotFoundError("No mouses found.")

    if not keyboard:
        raise DeviceNotFoundError("No keyboards found.")

    return UInput.from_device(mouse, keyboard, name="mouse-swipe-virtual-device")


def remove_virtual_device(virtual_device: UInput):
    try:
        if virtual_device:
            virtual_device.close()
    except OSError as e:
        logger.debug("Failed to close virtual device: %s", e)


def emulate_event(type: int, code: int, value: int, virtual_device: UInput):
    virtual_device.write(type, code, value)
    if code == ecodes.REL_WHEEL:
        virtual_device.write(type, ecodes.REL_WHEEL_HI_RES, 120 if value > 0 else -120)
    if code == ecodes.REL_HWHEEL:
        virtual_device.write(type, ecodes.REL_HWHEEL_HI_RES, 120 if value > 0 else -120)
    virtual_device.syn()


def emulate_key_press(keys: list[str], virtual_device: UInput):
    for key in keys:
        virtual_device.write(ecodes.EV_KEY, ecodes.ecodes[key], 1)
    virtual_device.syn()

    for key in reversed(keys):
        virtual_device.write(ecodes.EV_KEY, ecodes.ecodes[key], 0)
    virtual_device.syn()
