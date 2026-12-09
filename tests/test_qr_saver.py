"""تست‌های core.qr_saver."""

import os
from datetime import datetime

from PIL import Image

from core import QRGenerator, QRSaver
from utils import file_utils


def _sample_image() -> Image.Image:
    return QRGenerator().generate("https://example.com")


def test_save_to_path_creates_file(tmp_path):
    saver = QRSaver()
    target = os.path.join(tmp_path, "myqr.png")
    result = saver.save_to_path(_sample_image(), target)
    assert os.path.exists(result)
    assert result == target


def test_save_to_path_ensures_png_extension(tmp_path):
    saver = QRSaver()
    target = os.path.join(tmp_path, "noextension")
    result = saver.save_to_path(_sample_image(), target)
    assert result.lower().endswith(".png")
    assert os.path.exists(result)


def test_save_to_path_uppercase_png_extension_stays_valid(tmp_path):
    # B5: پسوند .PNG (حروف بزرگ) باید به PNG معتبر منجر شود (format صریح)
    saver = QRSaver()
    target = os.path.join(tmp_path, "MyQR.PNG")
    result = saver.save_to_path(_sample_image(), target)
    with open(result, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n"


def test_save_auto_with_fixed_timestamp_is_predictable(tmp_path):
    # B11: timestamp ثابت → نام دقیقاً قابل پیش‌بینی (تست‌پذیر)
    saver = QRSaver()
    ts = datetime(2026, 1, 1, 12, 0, 0)
    link = "https://example.com/a?x=1"
    expected_name = file_utils.build_auto_filename(link, ts)
    result = saver.save_auto(_sample_image(), tmp_path, link, timestamp=ts)
    assert os.path.basename(result) == expected_name
    assert os.path.exists(result)


def test_save_auto_default_uses_current_time(tmp_path):
    # B11: بدون timestamp، از زمان فعلی استفاده شود (فقط بررسی وجود فایل)
    saver = QRSaver()
    result = saver.save_auto(_sample_image(), tmp_path, "https://example.com/a?x=1")
    assert os.path.basename(result).startswith("QR_")
    assert os.path.exists(result)
