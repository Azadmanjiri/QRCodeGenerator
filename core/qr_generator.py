"""تولید QR Code — بدون وابستگی به PyQt."""

from io import BytesIO
from typing import Optional

import qrcode
from PIL import Image

from config import settings
from utils import image_utils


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

    def generate(self, data: str, logo_path: Optional[str] = None) -> Image.Image:
        """تولید تصویر QR از رشته داده (بازگشت: PIL.Image خالص). در صورت خالی بودن ValueError پرتاب می‌شود.

        اگر `logo_path` داده شود، لوگو در مرکز درج شده و error_correction به‌صورت خودکار
        به `H` ارتقا می‌یابد تا اسکن با وجود لوگو ممکن بماند.

        نکته: `fit=True` باعث می‌شود `version` فقط به‌عنوان «حداقل نسخه» عمل کند و در صورت نیاز
        (داده بلندتر) QR بزرگ‌تر شود؛ بنابراین مقدار version در settings گمراه‌کننده نیست.
        """
        if not data or not str(data).strip():
            raise ValueError("داده ورودی نباید خالی باشد.")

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
        img = qr.make_image(
            fill_color=self.config.get("fill_color", "black"),
            back_color=self.config.get("back_color", "white"),
        )
        # qrcode.make_image() یک wrapper (PilImage/QrImage) برمی‌گرداند؛ آن را به PIL.Image خالص تبدیل می‌کنیم.
        image = img.get_image() if hasattr(img, "get_image") else img

        if logo_path:
            logo = image_utils.load_logo(logo_path)
            image = image_utils.apply_logo(image, logo)

        return image

    def to_png_bytes(self, image: Image.Image) -> bytes:
        """تبدیل تصویر PIL خالص به بایت PNG (برای تست‌پذیری و انتقال به UI)."""
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.read()
