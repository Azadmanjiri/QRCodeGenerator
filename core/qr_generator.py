"""تولید QR Code — بدون وابستگی به PyQt."""

from io import BytesIO

import qrcode
from PIL import Image

from config import settings


class QRGenerator:
    def __init__(self, config=None):
        self.config = dict(settings.QR_CONFIG)
        if config:
            self.config.update(config)

    def _get_error_correction(self) -> bytes:
        level = str(self.config.get("error_correction", "L")).upper()
        mapping = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H,
        }
        return mapping.get(level, qrcode.constants.ERROR_CORRECT_L)

    def generate(self, data: str) -> Image.Image:
        """تولید تصویر QR از رشته داده (بازگشت: PIL.Image خالص). در صورت خالی بودن ValueError پرتاب می‌شود.

        نکته: `fit=True` باعث می‌شود `version` فقط به‌عنوان «حداقل نسخه» عمل کند و در صورت نیاز
        (داده بلندتر) QR بزرگ‌تر شود؛ بنابراین مقدار version در settings گمراه‌کننده نیست.
        """
        if not data or not str(data).strip():
            raise ValueError("داده ورودی نباید خالی باشد.")

        qr = qrcode.QRCode(
            version=self.config.get("version"),
            error_correction=self._get_error_correction(),
            box_size=self.config.get("box_size", 10),
            border=self.config.get("border", 4),
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(
            fill_color=self.config.get("fill_color", "black"),
            back_color=self.config.get("back_color", "white"),
        )
        # qrcode.make_image() یک wrapper (PilImage/QrImage) برمی‌گرداند؛ آن را به PIL.Image خالص تبدیل می‌کنیم.
        return img.get_image() if hasattr(img, "get_image") else img

    def to_png_bytes(self, image: Image.Image) -> bytes:
        """تبدیل تصویر PIL خالص به بایت PNG (برای تست‌پذیری و انتقال به UI)."""
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.read()
