"""تولید QR Code — بدون وابستگی به PyQt."""

from io import BytesIO
from typing import Optional, Tuple

import qrcode
from PIL import Image

from config import settings
from utils import color_utils, image_utils, palette_extractor


class QRGenerator:
    def __init__(self, config=None):
        self.config = dict(settings.QR_CONFIG)
        if config:
            self.config.update(config)

    def _get_error_correction(self, level: Optional[str] = None) -> int:
        if level is None:
            level = str(self.config.get("error_correction", "L")).upper()
        else:
            level = str(level).upper()
        mapping = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H,
        }
        return mapping.get(level, qrcode.constants.ERROR_CORRECT_L)

    def generate(
        self,
        data: str,
        logo_path: Optional[str] = None,
        color_mode: Optional[str] = None,
        custom_foreground: Optional[str] = None,
        custom_background: Optional[str] = None,
    ) -> Image.Image:
        """تولید تصویر QR با پشتیبانی از لوگو و رنگ‌آمیزی هوشمند.

        - color_mode="auto" (پیش‌فرض با لوگو): پالت از لوگو استخراج می‌شود.
        - color_mode="classic": مشکی/سفید.
        - color_mode="custom": رنگ‌های custom_foreground/custom_background استفاده می‌شود.

        بدون لوگو و color_mode=None → رفتار کلاسیک (سازگاری عقب‌رو).
        """
        if not data or not str(data).strip():
            raise ValueError("داده ورودی نباید خالی باشد.")

        fg_hex, bg_hex, palette = self._resolve_colors(
            color_mode, logo_path, custom_foreground, custom_background
        )

        # در حالت بدون لوگو، EC کاربر (پیش‌فرض L) حفظ می‌شود؛ فقط با لوگو به H ارتقا می‌یابد.
        if logo_path:
            forced = settings.LOGO_CONFIG["forced_error_correction"]
            error_correction = self._get_error_correction(level=forced)
        else:
            error_correction = self._get_error_correction()

        qr = qrcode.QRCode(
            version=self.config.get("version"),
            error_correction=error_correction,
            box_size=self.config.get("box_size", 10),
            border=self.config.get("border", 4),
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=fg_hex, back_color=bg_hex)
        # qrcode.make_image() یک wrapper (PilImage/QrImage) برمی‌گرداند؛ آن را به PIL.Image خالص تبدیل می‌کنیم.
        image = img.get_image() if hasattr(img, "get_image") else img

        if logo_path:
            logo = image_utils.load_logo(logo_path)
            # اگر پالت فعال بود، حاشیه لوگو هم‌رنگ پس‌زمینه شود
            border_color = bg_hex if palette else None
            image = image_utils.apply_logo(image, logo, border_color=border_color)

        return image

    def _resolve_colors(
        self,
        color_mode: Optional[str],
        logo_path: Optional[str],
        custom_foreground: Optional[str],
        custom_background: Optional[str],
    ) -> Tuple[str, str, Optional[palette_extractor.QRPalette]]:
        """تعیین (foreground_hex, background_hex, palette_or_None) بر اساس حالت رنگ."""
        mode = color_mode or (settings.DEFAULT_COLOR_MODE if logo_path else "classic")
        if mode not in settings.COLOR_MODES:
            mode = "classic"

        if mode == "custom" and custom_foreground and custom_background:
            return custom_foreground, custom_background, None

        if mode == "auto" and logo_path and settings.PALETTE_CONFIG["enabled"]:
            logo = image_utils.load_logo(logo_path)
            palette = palette_extractor.build_qr_palette(logo)
            return (
                color_utils.rgb_to_hex(palette.foreground),
                color_utils.rgb_to_hex(palette.background),
                palette,
            )

        # classic یا fallback
        return (
            self.config.get("fill_color", "black"),
            self.config.get("back_color", "white"),
            None,
        )

    def to_png_bytes(self, image: Image.Image) -> bytes:
        """تبدیل تصویر PIL خالص به بایت PNG (برای تست‌پذیری و انتقال به UI)."""
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.read()
