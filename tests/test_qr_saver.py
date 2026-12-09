"""تست‌های core.qr_saver."""

import os
from datetime import datetime

from PIL import Image

from core import QRGenerator, QRSaver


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


def test_sanitize_filename_removes_invalid_chars():
    saver = QRSaver()
    cleaned = saver._sanitize_filename('a/b:c*d?e"f<g>h|i')
    assert not any(c in cleaned for c in '/:\\*?"<>|')


def test_save_auto_creates_named_file(tmp_path):
    saver = QRSaver()
    ts = datetime(2026, 1, 1, 12, 0, 0)
    expected = saver.save_auto(_sample_image(), tmp_path, "https://example.com/a?x=1")
    # verify a file was created in tmp_path
    files = list(tmp_path.glob("QR_*.png"))
    assert len(files) == 1
    assert os.path.samefile(files[0], expected)
