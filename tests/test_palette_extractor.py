"""تست‌های utils.palette_extractor."""

from PIL import Image

from utils import palette_extractor


def _make_logo(colors, size=(100, 100)) -> Image.Image:
    img = Image.new("RGB", size, colors[0])
    band = size[1] // len(colors)
    for i, c in enumerate(colors):
        img.paste(c, (0, i * band, size[0], (i + 1) * band))
    return img


def test_extract_palette_returns_colors():
    logo = _make_logo([(255, 0, 0), (0, 0, 255), (0, 255, 0)])
    colors = palette_extractor.extract_palette(logo, num_colors=5)
    assert len(colors) >= 2


def test_extract_palette_sorted_by_frequency():
    # قرمز غالب است
    logo = _make_logo([(255, 0, 0), (0, 0, 255), (0, 255, 0)], size=(100, 100))
    logo.paste((255, 0, 0), (0, 0, 100, 80))  # ۸۰٪ قرمز
    colors = palette_extractor.extract_palette(logo, num_colors=5)
    assert len(colors) >= 1
    # اولین رنگ باید قرمز (تیره) باشد — luminance پایین‌تر
    from utils import color_utils
    assert colors[0] == (255, 0, 0) or color_utils.relative_luminance(colors[0]) < 0.6


def test_build_qr_palette_has_good_contrast():
    # لوگوی قرمز تیره + سفید
    logo = _make_logo([(200, 0, 0), (255, 255, 255)])
    palette = palette_extractor.build_qr_palette(logo)
    assert palette.contrast_ratio >= 4.5
    assert palette.foreground != palette.background


def test_build_qr_palette_skips_transparent():
    # لوگوی نصف شفاف + نصف قرمز؛ شفاف روی سفید کامپوزیت می‌شود → پالت باید شامل قرمز باشد
    logo = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    logo.paste((255, 0, 0, 255), (0, 0, 50, 50))
    palette = palette_extractor.build_qr_palette(logo)
    # رنگ قرمز باید در پالت خام موجود باشد (شفاف نادیده گرفته شده)
    assert (255, 0, 0) in palette.source_colors or any(c[0] > 200 for c in palette.source_colors)
    # پس‌زمینه باید روشن (سفید یا نزدیک آن) باشد
    from utils import color_utils
    assert color_utils.relative_luminance(palette.background) >= 0.85


def test_build_qr_palette_fully_transparent_uses_fallback():
    # لوگوی کاملاً شفاف → پس از کامپوزیت روی سفید، فقط سفید باقی می‌ماند → fallback مشکی/سفید
    logo = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    palette = palette_extractor.build_qr_palette(logo)
    assert palette.foreground == (0, 0, 0)
    assert palette.background == (255, 255, 255)


def test_build_qr_palette_has_accent():
    logo = _make_logo([(20, 120, 200), (255, 255, 255)])
    palette = palette_extractor.build_qr_palette(logo)
    assert isinstance(palette.accent, tuple)
    assert len(palette.accent) == 3
