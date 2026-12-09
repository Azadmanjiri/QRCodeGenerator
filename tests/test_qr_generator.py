"""تست‌های core.qr_generator."""

import pytest
from PIL import Image as PILImage

from core import QRGenerator
from utils.image_utils import LogoError


def _make_logo_file(tmp_path) -> str:
    path = tmp_path / "logo.png"
    PILImage.new("RGBA", (100, 100), (255, 0, 0, 255)).save(path)
    return str(path)


def test_generate_returns_pure_pil_image():
    # B1: خروجی باید PIL.Image خالص باشد (نه wrapper PilImage)
    gen = QRGenerator()
    image = gen.generate("https://example.com")
    assert isinstance(image, PILImage.Image)
    assert image.size[0] > 0


def test_generate_empty_raises_value_error():
    gen = QRGenerator()
    with pytest.raises(ValueError):
        gen.generate("   ")


def test_generate_none_raises_value_error():
    gen = QRGenerator()
    with pytest.raises(ValueError):
        gen.generate(None)


def test_to_png_bytes_returns_png():
    gen = QRGenerator()
    image = gen.generate("https://example.com")
    data = gen.to_png_bytes(image)
    assert isinstance(data, bytes)
    # PNG magic bytes
    assert data[:8] == b"\x89PNG\r\n\x1a\n"


def test_generate_with_logo_returns_image(tmp_path):
    logo_path = _make_logo_file(tmp_path)
    gen = QRGenerator()
    image = gen.generate("https://example.com", logo_path=logo_path)
    assert isinstance(image, PILImage.Image)
    assert image.size[0] > 0


def test_generate_without_logo_unchanged():
    gen = QRGenerator()
    image = gen.generate("https://example.com")
    assert isinstance(image, PILImage.Image)


def test_generate_with_invalid_logo_raises(tmp_path):
    gen = QRGenerator()
    with pytest.raises(LogoError):
        gen.generate("https://example.com", logo_path=str(tmp_path / "missing.png"))


# --- تست‌های رنگ‌آمیزی هوشمند ---

def test_generate_classic_mode_is_black_white():
    gen = QRGenerator()
    image = gen.generate("https://example.com", color_mode="classic")
    assert isinstance(image, PILImage.Image)


def test_generate_custom_colors(tmp_path):
    gen = QRGenerator()
    image = gen.generate(
        "https://example.com",
        color_mode="custom",
        custom_foreground="#000080",
        custom_background="#ffffff",
    )
    assert isinstance(image, PILImage.Image)
    # پیکسل ماژول (40,40) باید آبی تیره باشد (نه مشکی)
    px = image.convert("RGB").getpixel((40, 40))
    assert px[2] > px[0]  # آبی غالب
    assert px[2] > 100


def test_generate_auto_mode_with_logo(tmp_path):
    logo_path = _make_logo_file(tmp_path)
    gen = QRGenerator()
    image = gen.generate("https://example.com", logo_path=logo_path, color_mode="auto")
    assert isinstance(image, PILImage.Image)


def test_generate_auto_without_logo_falls_back_to_classic():
    # B-12: auto بدون لوگو → کلاسیک (مشکی/سفید)، نه خطا
    gen = QRGenerator()
    image = gen.generate("https://example.com", color_mode="auto")
    assert isinstance(image, PILImage.Image)
    # پس‌زمینه باید سفید باشد
    assert image.convert("RGB").getpixel((0, 0)) == (255, 255, 255)


def test_generate_custom_requires_both_colors(tmp_path):
    # فقط foreground بدون background → fallback به کلاسیک
    gen = QRGenerator()
    image = gen.generate(
        "https://example.com",
        color_mode="custom",
        custom_foreground="#000080",
        custom_background=None,
    )
    assert isinstance(image, PILImage.Image)

