"""تنظیمات مرکزی و ثابت‌های پروژه QR Code Generator."""

import os

# تنظیمات تولید QR Code
QR_CONFIG = {
    "version": 1,
    "error_correction": "L",
    "box_size": 10,
    "border": 4,
    "fill_color": "black",
    "back_color": "white",
}

DISPLAY_SIZE = (300, 300)
WINDOW_SIZE = (500, 600)
DEFAULT_SAVE_DIR = os.path.expanduser("~/Desktop")
MESSAGE_TIMEOUT_MS = 3000
COLOR_SUCCESS = "green"
COLOR_ERROR = "red"
FILE_EXTENSION = ".png"
MAX_LINK_LENGTH_FOR_FILENAME = 30
