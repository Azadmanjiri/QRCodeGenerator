"""توابع خالص (pure) و قابل‌تست برای بارگذاری و درج لوگو روی تصویر QR.

این ماژول بدون وابستگی به PyQt است؛ تمام پردازش تصویر در این لایه انجام می‌شود
و UI فقط فراخوانی می‌کند.
"""

from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps

from config import settings
from utils import color_utils


class LogoError(ValueError):
    """خطای مربوط به لوگوی نامعتبر."""
    pass


def load_logo(logo_path: str) -> Image.Image:
    """بارگذاری لوگو از مسیر و تبدیل به RGBA. در صورت خطا LogoError پرتاب می‌شود.

    - مسیر نباید خالی باشد.
    - فایل باید وجود داشته باشد.
    - پسوند باید در settings.LOGO_CONFIG["allowed_extensions"] باشد.
    - تصویر باید سالم باز شود.
    """
    if not logo_path:
        raise LogoError("مسیر لوگو خالی است.")

    path = Path(logo_path)
    if not path.exists():
        raise LogoError(f"فایل لوگو یافت نشد: {logo_path}")

    allowed = settings.LOGO_CONFIG["allowed_extensions"]
    if path.suffix.lower() not in allowed:
        raise LogoError(
            "فرمت لوگو پشتیبانی نمی‌شود. مجاز: " + ", ".join(allowed)
        )

    try:
        logo = Image.open(path)
        logo.load()  # اطمینان از سالم بودن فایل
    except Exception as e:
        raise LogoError(f"خطا در بارگذاری لوگو: {e}") from e

    # تبدیل به RGBA برای پشتیبانی از شفافیت
    return logo.convert("RGBA")


def _fit_logo_to_square(logo: Image.Image, target_size: int) -> Image.Image:
    """تناسب‌بخشی لوگو داخل یک مربع target_size با حفظ نسبت ابعاد."""
    return ImageOps.contain(logo, (target_size, target_size))


def apply_logo(
    qr_image: Image.Image,
    logo: Image.Image,
    max_ratio: Optional[float] = None,
    border_ratio: Optional[float] = None,
    border_color: Optional[str] = None,
) -> Image.Image:
    """درج لوگو در مرکز تصویر QR و بازگرداندن یک کپی جدید (تصویر اصلی تغییر نمی‌کند).

    - max_ratio: نسبت حداکثر عرض لوگو به عرض QR (پیش‌فرض از settings).
    - border_ratio: نسبت حاشیه دور لوگو به عرض QR (پیش‌فرض از settings).
    - border_color: رنگ hex حاشیه (مثلاً "#ffffff"). None = سفید. برای هماهنگی
      با پس‌زمینه QR در حالت رنگ‌آمیزی هوشمند استفاده می‌شود.
    """
    if max_ratio is None:
        max_ratio = settings.LOGO_CONFIG["max_ratio"]
    if border_ratio is None:
        border_ratio = settings.LOGO_CONFIG["border_ratio"]

    if not (0 < max_ratio <= 0.5):
        raise LogoError("max_ratio باید بین ۰ و ۰.۵ باشد.")
    if not (0 <= border_ratio <= 0.2):
        raise LogoError("border_ratio باید بین ۰ و ۰.۲ باشد.")

    qr = qr_image.convert("RGBA")
    qr_width, qr_height = qr.size
    target_size = int(min(qr_width, qr_height) * max_ratio)
    if target_size < 1:
        raise LogoError("تصویر QR برای درج لوگو بسیار کوچک است.")

    logo_fitted = _fit_logo_to_square(logo, target_size)

    # لایه حاشیه (رنگ قابل تنظیم برای هماهنگی با پس‌زمینه QR)
    border = int(min(qr_width, qr_height) * border_ratio)
    canvas_size = max(logo_fitted.width, logo_fitted.height) + border * 2
    border_rgb = (255, 255, 255, 255)
    if border_color:
        r, g, b = color_utils.hex_to_rgb(border_color)
        border_rgb = (r, g, b, 255)
    background = Image.new("RGBA", (canvas_size, canvas_size), border_rgb)

    # قرار دادن لوگو در مرکز canvas
    offset_x = (canvas_size - logo_fitted.width) // 2
    offset_y = (canvas_size - logo_fitted.height) // 2
    background.alpha_composite(logo_fitted, (offset_x, offset_y))

    # قرار دادن canvas در مرکز QR
    pos_x = (qr_width - canvas_size) // 2
    pos_y = (qr_height - canvas_size) // 2
    qr.alpha_composite(background, (pos_x, pos_y))

    # خروجی نهایی RGB (پس‌زمینه شفاف برای اسکنر بهتر است)
    return qr.convert("RGB")
