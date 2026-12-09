"""توابع خالص (pure) و قابل‌تست برای کار با فایل و نام فایل."""

import re
from datetime import datetime
from pathlib import Path

from config import settings

# کاراکترهای غیرمجاز در نام فایل ویندوز
_INVALID_FILENAME_CHARS = re.compile(r'[\\/:*?"<>|]')


def ensure_png_extension(path: str) -> str:
    """اطمینان از اینکه مسیر با پسوند .png تمام می‌شود."""
    if not path.lower().endswith(settings.FILE_EXTENSION):
        path += settings.FILE_EXTENSION
    return path


def sanitize_filename(text: str, max_length: int = settings.MAX_LINK_LENGTH_FOR_FILENAME) -> str:
    """پاکسازی کاراکترهای غیرمجاز از نام فایل."""
    cleaned = _INVALID_FILENAME_CHARS.sub("_", text)
    cleaned = cleaned.strip()
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned or "link"


def build_auto_filename(link: str, timestamp: datetime) -> str:
    """ساخت نام فایل خودکار به شکل QR_<short_link>_<timestamp>.png."""
    short_link = sanitize_filename(link.strip(), settings.MAX_LINK_LENGTH_FOR_FILENAME)
    stamp = timestamp.strftime("%Y%m%d_%H%M%S")
    return f"QR_{short_link}_{stamp}.png"


def get_default_save_path() -> str:
    """مسیر پیش‌فرض ذخیره (دسکتاپ)."""
    return Path(settings.DEFAULT_SAVE_DIR).expanduser().__str__()


def default_save_file_name() -> str:
    """نام پیش‌فرض فایل ذخیره دستی: qrcode_<timestamp>.png"""
    from datetime import datetime
    return f"qrcode_{datetime.now().strftime('%Y%m%d_%H%M%S')}{settings.FILE_EXTENSION}"
