"""ذخیره‌سازی تصویر QR — بدون وابستگی به PyQt."""

import os
from datetime import datetime
from pathlib import Path

from PIL import Image

from config import settings
from utils import file_utils


class QRSaver:
    def save_to_path(self, image: Image.Image, file_path: str) -> str:
        """ذخیره تصویر با اطمینان از پسوند .png و بازگرداندن مسیر نهایی."""
        file_path = file_utils.ensure_png_extension(file_path)
        parent = os.path.dirname(file_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        image.save(file_path)
        return file_path

    def save_auto(self, image: Image.Image, folder_path: str, link_text: str) -> str:
        """ساخت نام خودکار QR_<short_link>_<timestamp>.png و ذخیره در پوشه داده شده."""
        timestamp = datetime.now()
        filename = file_utils.build_auto_filename(link_text, timestamp)
        file_path = os.path.join(folder_path, filename)
        return self.save_to_path(image, file_path)

    def _sanitize_filename(self, text: str) -> str:
        return file_utils.sanitize_filename(text, settings.MAX_LINK_LENGTH_FOR_FILENAME)
