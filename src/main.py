#!/usr/bin/python3

import logging
import sys

from systemd.journal import JournalHandler

from config import read_config_file
from daemon import Daemon
from virtual_device import (
    create_virtual_device,
    remove_virtual_device,
)

if __name__ == "__main__":
    mouses, tasks = [], []

    logger = logging.getLogger("mouse-swipe")
    logger.addHandler(JournalHandler())
    logger.addHandler(logging.StreamHandler())
    logger.setLevel(logging.INFO)
    virtual_device = None

    try:
        virtual_device = create_virtual_device()
        config_swipe_buttons, config_devices = read_config_file()
        daemon = Daemon(virtual_device, config_swipe_buttons, config_devices).run_forever()
    except ValueError as e:
        logger.error("%s", e)
        sys.exit(1)
    except Exception:
        logger.exception("Startup failed")
        sys.exit(1)
    finally:
        remove_virtual_device(virtual_device)
