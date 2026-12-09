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

# تنظیمات لوگو (درج لوگوی شخصی در مرکز QR)
LOGO_CONFIG = {
    "max_ratio": 0.20,                       # حداکثر نسبت عرض لوگو به عرض QR (0.0 تا 0.5)
    "border_ratio": 0.05,                    # نسبت حاشیه سفید دور لوگو به عرض QR
    "forced_error_correction": "H",          # سطح EC اجباری هنگام درج لوگو
    "allowed_extensions": (".png", ".jpg", ".jpeg", ".bmp", ".gif"),
}

# اندازه پیش‌نمایش لوگو در UI (پیکسل)
LOGO_PREVIEW_SIZE = (64, 64)

# تنظیمات پالت رنگی QR بر اساس لوگو (رنگ‌آمیزی هوشمند)
PALETTE_CONFIG = {
    "enabled": True,                          # فعال بودن رنگ‌آمیزی خودکار
    "num_colors": 5,                          # تعداد رنگ‌های استخراجی از لوگو
    "quantize_size": (100, 100),              # ابعاد کوچک‌سازی برای استخراج
    "min_contrast_ratio": 4.5,                # حداقل نسبت کنتراست WCAG (AA)
    "foreground_max_luminance": 0.60,         # حداکثر روشنایی رنگ ماژول
    "background_min_luminance": 0.85,         # حداقل روشنایی رنگ پس‌زمینه
    "fallback_foreground": "#000000",
    "fallback_background": "#ffffff",
}

# حالت‌های قابل انتخاب رنگ در UI
COLOR_MODES = ("auto", "classic", "custom")
DEFAULT_COLOR_MODE = "auto"
