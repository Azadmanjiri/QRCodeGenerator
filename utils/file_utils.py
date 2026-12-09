"""توابع خالص (pure) و قابل‌تست برای کار با فایل و نام فایل."""

import re
from datetime import datetime

from config import settings

# کاراکترهای غیرمجاز در نام فایل ویندوز
_INVALID_FILENAME_CHARS = re.compile(r'[\\/:*?"<>|]')
# کاراکترهای کنترلی ASCII که باید کاملاً حذف شوند
_CONTROL_CHARS = re.compile(r"[\x00-\x1f]")


def ensure_png_extension(path: str) -> str:
    """اطمینان از اینکه مسیر با پسوند .png تمام می‌شود."""
    if not path.lower().endswith(settings.FILE_EXTENSION):
        path += settings.FILE_EXTENSION
    return path


def sanitize_filename(text: str, max_length: int = settings.MAX_LINK_LENGTH_FOR_FILENAME) -> str:
    """پاکسازی نام فایل: حذف کاراکترهای غیرمجاز/کنترلی، فاصله و نقطه انتهایی.

    برای مقادیر نامعتبر یا خالی، رشته "link" بازگردانده می‌شود.
    """
    if not isinstance(text, str):
        return "link"

    # مقادیر نامعتبر (صفر/منفی) → محدودیت طول حذف می‌شود؛ در نهایت نام امن بازگردانده می‌شود
    cleaned = _INVALID_FILENAME_CHARS.sub("_", text)
    cleaned = _CONTROL_CHARS.sub("", cleaned)
    cleaned = cleaned.strip().strip(".")
    if max_length and max_length > 0:
        cleaned = cleaned[: int(max_length)]
    return cleaned or "link"


def build_auto_filename(link: str, timestamp: datetime) -> str:
    """ساخت نام فایل خودکار به شکل QR_<short_link>_<timestamp>.png."""
    short_link = sanitize_filename(link, settings.MAX_LINK_LENGTH_FOR_FILENAME)
    stamp = timestamp.strftime("%Y%m%d_%H%M%S")
    return f"QR_{short_link}_{stamp}{settings.FILE_EXTENSION}"


def get_default_save_path() -> str:
    """مسیر پیش‌فرض ذخیره (دسکتاپ). DEFAULT_SAVE_DIR از قبل با expanduser بسط شده است."""
    return settings.DEFAULT_SAVE_DIR


def default_save_file_name() -> str:
    """نام پیش‌فرض فایل ذخیره دستی: qrcode_<timestamp>.png"""
    return f"qrcode_{datetime.now().strftime('%Y%m%d_%H%M%S')}{settings.FILE_EXTENSION}"
