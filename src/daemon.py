import asyncio
import logging

from evdev import UInput

from devices import get_mouses, ungrab_mouses, watch_for_device_changes
from handler import handle_mouse_events
from swipe_button import SwipeButton

logger = logging.getLogger("mouse-swipe")


class Daemon:
    def __init__(self, virtual_device: UInput, swipe_buttons: list[SwipeButton], devices: set[str]):
        self.virtual_device = virtual_device
        self.swipe_buttons = swipe_buttons
        self.devices = devices
        self.mouses = []
        self.tasks = []

    def run_forever(self):
        while True:
            try:
                asyncio.run(self.run_tasks())
            except KeyboardInterrupt:
                print("Exiting..")
                break

    async def run_tasks(self):
        try:
            self.mouses, device_paths = get_mouses(self.devices, self.swipe_buttons)
            self.tasks = [
                asyncio.create_task(handle_mouse_events(m, self.virtual_device))
                for m in self.mouses
            ]
            self.tasks.append(asyncio.create_task(watch_for_device_changes(device_paths)))
            await asyncio.wait(self.tasks, return_when=asyncio.FIRST_COMPLETED)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Task failed, restarting..")
        finally:
            ungrab_mouses(self.mouses)
            await self.cancel_tasks()

    async def cancel_tasks(self):
        for task in self.tasks:
            task.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
