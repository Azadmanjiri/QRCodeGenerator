"""تنظیمات مرکزی و ثابت‌های پروژه QR Code Generator."""

import os

# تنظیمات تولید QR Code
# NOTE: `version=None` یعنی خود QRCode با `fit=True` نسخه را بر اساس داده انتخاب می‌کند
# (داده کوتاه → نسخه ۱، داده بلندتر → نسخه‌های بزرگ‌تر). اگر مقدار عددی گذاشته شود،
# فقط به‌عنوان «حداقل نسخه» عمل می‌کند و ممکن است گمراه‌کننده باشد.
QR_CONFIG = {
    "version": None,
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
# آیا پس از ذخیره، پیام «باز کردن پوشه» نمایش داده شود؟ (بهبود UX ذخیره مکرر)
ASK_OPEN_FOLDER = True
