"""ذخیره‌سازی تصویر QR — بدون وابستگی به PyQt."""

import os
from datetime import datetime
from typing import Optional

from PIL import Image

from utils import file_utils


class QRSaver:
    def save_to_path(self, image: Image.Image, file_path: str) -> str:
        """ذخیره تصویر با اطمینان از پسوند .png و بازگرداندن مسیر نهایی."""
        file_path = file_utils.ensure_png_extension(file_path)
        parent = os.path.dirname(file_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        # format صریح → مستقل از پسوند (مهم برای فایل‌های .PNG با حروف بزرگ)
        image.save(file_path, format="PNG")
        return file_path

    def save_auto(self, image: Image.Image, folder_path: str, link_text: str,
                  timestamp: Optional[datetime] = None) -> str:
        """ساخت نام خودکار QR_<short_link>_<timestamp>.png و ذخیره در پوشه داده شده.

        timestamp اختیاری است تا امکان تست با زمان ثابت وجود داشته باشد.
        """
        if timestamp is None:
            timestamp = datetime.now()
        filename = file_utils.build_auto_filename(link_text, timestamp)
        file_path = os.path.join(folder_path, filename)
        return self.save_to_path(image, file_path)
