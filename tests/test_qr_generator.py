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
