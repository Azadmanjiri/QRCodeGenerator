"""تست‌های utils.image_utils."""

import pytest
from PIL import Image

from utils import image_utils
from utils.image_utils import LogoError


def _make_logo(size=(100, 100), color=(255, 0, 0, 255)) -> Image.Image:
    return Image.new("RGBA", size, color)


def _make_qr(size=(300, 300)) -> Image.Image:
    return Image.new("RGB", size, (255, 255, 255))


def test_load_logo_valid_png(tmp_path):
    path = tmp_path / "logo.png"
    _make_logo().save(path)
    logo = image_utils.load_logo(str(path))
    assert isinstance(logo, Image.Image)
    assert logo.mode == "RGBA"


def test_load_logo_missing_file_raises(tmp_path):
    with pytest.raises(LogoError):
        image_utils.load_logo(str(tmp_path / "nope.png"))


def test_load_logo_invalid_extension_raises(tmp_path):
    path = tmp_path / "logo.txt"
    path.write_text("not an image")
    with pytest.raises(LogoError):
        image_utils.load_logo(str(path))


def test_load_logo_empty_path_raises():
    with pytest.raises(LogoError):
        image_utils.load_logo("")


def test_load_logo_corrupt_file_raises(tmp_path):
    path = tmp_path / "corrupt.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\nGARBAGE")
    with pytest.raises(LogoError):
        image_utils.load_logo(str(path))


def test_apply_logo_returns_rgb_image():
    qr = _make_qr()
    logo = _make_logo()
    result = image_utils.apply_logo(qr, logo)
    assert isinstance(result, Image.Image)
    assert result.mode == "RGB"
    assert result.size == qr.size


def test_apply_logo_does_not_mutate_original():
    qr = _make_qr()
    logo = _make_logo()
    original_bytes = qr.tobytes()
    image_utils.apply_logo(qr, logo)
    assert qr.tobytes() == original_bytes


def test_apply_logo_invalid_ratio_raises():
    qr = _make_qr()
    logo = _make_logo()
    with pytest.raises(LogoError):
        image_utils.apply_logo(qr, logo, max_ratio=0.9)
    with pytest.raises(LogoError):
        image_utils.apply_logo(qr, logo, max_ratio=0)
    with pytest.raises(LogoError):
        image_utils.apply_logo(qr, logo, border_ratio=-0.1)


def test_apply_logo_too_small_qr_raises():
    # 3x3 × max_ratio(0.20) = 0 → target_size < 1 → LogoError
    qr = Image.new("RGB", (3, 3), (255, 255, 255))
    logo = _make_logo()
    with pytest.raises(LogoError):
        image_utils.apply_logo(qr, logo)


def test_apply_logo_preserves_transparency():
    qr = Image.new("RGB", (300, 300), (255, 255, 255))
    logo = Image.new("RGBA", (50, 50), (0, 0, 0, 255))  # مشکی مات
    result = image_utils.apply_logo(qr, logo)
    center_pixel = result.getpixel((150, 150))
    assert center_pixel[0] < 128 and center_pixel[1] < 128 and center_pixel[2] < 128


def test_apply_logo_preserves_aspect_ratio(tmp_path):
    # لوگوی مستطیلی (پهن) باید بدون کشیدگی درج شود
    qr = _make_qr()
    logo = Image.new("RGBA", (200, 40), (0, 128, 255, 255))
    result = image_utils.apply_logo(qr, logo)
    assert result.size == qr.size
    # پیکسل مرکزی باید رنگ لوگو (آبی) باشد، نه سفید
    px = result.getpixel((150, 150))
    assert px[2] > 128  # آبی بالا
    assert px[0] < 128   # قرمز پایین
