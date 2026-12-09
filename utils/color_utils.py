"""توابع خالص (pure) برای کار با رنگ: روشنایی، کنتراست، و انتخاب جفت رنگ بهینه.

بدون وابستگی به PyQt؛ تمام محاسبات بر اساس استانداردهای WCAG 2.1 انجام می‌شود.
"""

from typing import List, Tuple

RGB = Tuple[int, int, int]


def _srgb_to_linear(channel: float) -> float:
    """تبدیل کانال sRGB [0..1] به linear برای محاسبه luminance."""
    if channel <= 0.03928:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: RGB) -> float:
    """محاسبه روشنایی نسبی طبق WCAG 2.1 (مقدار 0..1)."""
    r, g, b = (c / 255.0 for c in rgb[:3])
    return (
        0.2126 * _srgb_to_linear(r)
        + 0.7152 * _srgb_to_linear(g)
        + 0.0722 * _srgb_to_linear(b)
    )


def contrast_ratio(rgb1: RGB, rgb2: RGB) -> float:
    """نسبت کنتراست WCAG بین دو رنگ (مقدار 1..21)."""
    l1 = relative_luminance(rgb1)
    l2 = relative_luminance(rgb2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def rgb_to_hex(rgb: RGB) -> str:
    """تبدیل RGB به رشته hex (#RRGGBB)."""
    r, g, b = (max(0, min(255, int(c))) for c in rgb[:3])
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_rgb(hex_str: str) -> RGB:
    """تبدیل رشته hex (#RRGGBB یا RRGGBB یا RGB) به سه‌تایی RGB."""
    s = hex_str.lstrip("#").strip()
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError(f"رشته hex نامعتبر: {hex_str!r}")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def choose_best_pair(
    colors: List[RGB],
    min_contrast: float,
    fg_max_luminance: float,
    bg_min_luminance: float,
    fallback_fg: RGB = (0, 0, 0),
    fallback_bg: RGB = (255, 255, 255),
) -> Tuple[RGB, RGB, float]:
    """از لیست رنگ‌ها، بهترین جفت (foreground, background) را با بیشترین کنتراست انتخاب می‌کند.

    - foreground: باید luminance <= fg_max_luminance باشد (تیره‌تر = بهتر)
    - background: باید luminance >= bg_min_luminance باشد (روشن‌تر = بهتر)
    - اگر جفت معتبری با کنتراست کافی یافت نشد، از fallback استفاده می‌شود.

    خروجی: (foreground, background, contrast_ratio)
    """
    fg_candidates = [c for c in colors if relative_luminance(c) <= fg_max_luminance]
    bg_candidates = [c for c in colors if relative_luminance(c) >= bg_min_luminance]

    best_pair: Tuple[RGB, RGB, float] = (fallback_fg, fallback_bg, contrast_ratio(fallback_fg, fallback_bg))
    best_score = -1.0

    for fg in fg_candidates:
        for bg in bg_candidates:
            ratio = contrast_ratio(fg, bg)
            if ratio < min_contrast:
                continue
            # امتیاز: کنتراست + کمی ترجیح رنگ‌های تیره‌تر برای foreground
            score = ratio + (1.0 - relative_luminance(fg)) * 0.5
            if score > best_score:
                best_score = score
                best_pair = (fg, bg, ratio)

    return best_pair
