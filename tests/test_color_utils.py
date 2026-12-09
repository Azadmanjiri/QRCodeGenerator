"""تست‌های utils.color_utils."""

import pytest

from utils import color_utils


def test_relative_luminance_black_is_zero():
    assert color_utils.relative_luminance((0, 0, 0)) == 0.0


def test_relative_luminance_white_is_one():
    assert abs(color_utils.relative_luminance((255, 255, 255)) - 1.0) < 1e-6


def test_contrast_ratio_black_white_is_21():
    assert abs(color_utils.contrast_ratio((0, 0, 0), (255, 255, 255)) - 21.0) < 0.01


def test_contrast_ratio_same_color_is_one():
    assert abs(color_utils.contrast_ratio((100, 100, 100), (100, 100, 100)) - 1.0) < 1e-6


def test_contrast_ratio_is_symmetric():
    a = color_utils.contrast_ratio((30, 120, 200), (250, 250, 250))
    b = color_utils.contrast_ratio((250, 250, 250), (30, 120, 200))
    assert abs(a - b) < 1e-9


def test_hex_to_rgb_with_hash():
    assert color_utils.hex_to_rgb("#ff0000") == (255, 0, 0)


def test_hex_to_rgb_without_hash():
    assert color_utils.hex_to_rgb("00ff00") == (0, 255, 0)


def test_hex_to_rgb_short_form():
    assert color_utils.hex_to_rgb("#f00") == (255, 0, 0)


def test_hex_to_rgb_invalid_raises():
    with pytest.raises(ValueError):
        color_utils.hex_to_rgb("zzz")


def test_rgb_to_hex_roundtrip():
    assert color_utils.rgb_to_hex((18, 52, 86)) == "#123456"


def test_rgb_to_hex_clamps_out_of_range():
    assert color_utils.rgb_to_hex((300, -5, 128)) == "#ff0080"


def test_choose_best_pair_picks_high_contrast():
    colors = [(0, 0, 0), (255, 255, 255), (200, 200, 200), (100, 100, 100)]
    fg, bg, ratio = color_utils.choose_best_pair(
        colors, min_contrast=4.5, fg_max_luminance=0.6, bg_min_luminance=0.85
    )
    assert color_utils.contrast_ratio(fg, bg) >= 4.5
    assert ratio >= 4.5


def test_choose_best_pair_fallback_when_no_valid():
    # همه رنگ‌ها خاکستری متوسط → هیچ جفت معتبری با کنتراست کافی نیست
    colors = [(128, 128, 128), (130, 130, 130)]
    fg, bg, ratio = color_utils.choose_best_pair(
        colors, min_contrast=4.5, fg_max_luminance=0.6, bg_min_luminance=0.85
    )
    assert fg == (0, 0, 0)
    assert bg == (255, 255, 255)
