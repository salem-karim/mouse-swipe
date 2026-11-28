import asyncio
import copy
import logging

from evdev import InputDevice, list_devices

from mouse import Mouse
from swipe_button import SwipeButton

logger = logging.getLogger("mouse-swipe")


def get_mouses(config_devices: set[str], config_swipe_buttons: list[SwipeButton]):
    logger.info("Searching for mouses..")

    global device_paths
    input_devices = [InputDevice(path) for path in list_devices()]
    device_paths = {d.path for d in input_devices}
    mouses = []

    for input_device in input_devices:
        if input_device.name not in config_devices:
            logger.info("Ignoring device: " + input_device.name)
            continue

        try:
            capabilities = input_device.capabilities(verbose=True)
        except OSError as e:
            logger.debug("Cannot read capabilities of %s: %s", input_device.name, e)
            continue

        keys = capabilities.get(("EV_KEY", 1), [])
        rel_axes = capabilities.get(("EV_REL", 2), [])

        if ("BTN_RIGHT", 273) not in keys:
            continue

        if ("REL_X", 0) not in rel_axes or ("REL_Y", 1) not in rel_axes:
            logger.info(
                "Skipping " + input_device.name + ": no REL_X/REL_Y axes (not a pointer device)"
            )
            continue

        logger.info("Mouse found: " + input_device.name)
        mouse = Mouse(input_device.name, input_device, copy.deepcopy(config_swipe_buttons))

        try:
            mouse.input_device.grab()
        except OSError as e:
            logger.warning("Failed to grab %s: %s", input_device.name, e)
            continue

        mouses.append(mouse)
    return mouses, device_paths


def ungrab_mouses(mouses: list[Mouse]):
    for mouse in mouses:
        try:
            if mouse.input_device:
                mouse.input_device.ungrab()
        except OSError as e:
            logger.debug("Failed to ungrab %s: %s", mouse.input_device.name, e)


async def watch_for_device_changes(device_paths: set[str]):
    while True:
        await asyncio.sleep(5)
        if set(list_devices()) != device_paths:
            logger.info("Device change detected, restarting..")
            return
