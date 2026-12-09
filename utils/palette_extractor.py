"""استخراج پالت رنگی غالب از یک تصویر (لوگو) با Pillow. بدون وابستگی به PyQt."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from PIL import Image, ImageOps

from config import settings
from utils import color_utils

RGB = Tuple[int, int, int]


@dataclass(frozen=True)
class QRPalette:
    """پالت نهایی برای رنگ‌آمیزی QR."""
    foreground: RGB
    background: RGB
    accent: RGB
    contrast_ratio: float
    source_colors: List[RGB] = field(default_factory=list)


def _prepare_logo(logo: Image.Image) -> Image.Image:
    """آماده‌سازی لوگو: RGBA + چسباندن روی سفید (کاملاً شفاف حذف می‌شود)."""
    rgba = logo.convert("RGBA")
    background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    background.alpha_composite(rgba)
    return background.convert("RGB")


def extract_palette(logo: Image.Image, num_colors: Optional[int] = None) -> List[RGB]:
    """استخراج N رنگ غالب از لوگو (رنگ‌های کاملاً شفاف نادیده گرفته می‌شوند).

    خروجی: لیستی از RGB، مرتب‌شده بر اساس فراوانی (نزولی).
    """
    if num_colors is None:
        num_colors = settings.PALETTE_CONFIG["num_colors"]

    rgb = _prepare_logo(logo)
    size = settings.PALETTE_CONFIG["quantize_size"]
    rgb = ImageOps.contain(rgb, size)

    # کوانتیزه‌سازی (median cut)
    quantized = rgb.quantize(colors=max(2, num_colors), method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette()
    if palette is None:
        return []

    # شمارش فراوانی رنگ‌ها (getcolors خروجی را به‌صورت نزولی مرتب می‌کند)
    raw = quantized.getcolors(maxcolors=max(1, num_colors * 4)) or []
    color_counts: dict = {}
    for count, index in raw:
        r = palette[index * 3]
        g = palette[index * 3 + 1]
        b = palette[index * 3 + 2]
        color_counts[(r, g, b)] = color_counts.get((r, g, b), 0) + count

    return [c for c, _ in sorted(color_counts.items(), key=lambda kv: kv[1], reverse=True)]


def build_qr_palette(logo: Image.Image) -> QRPalette:
    """ساخت پالت نهایی QR از لوگو (foreground/background با کنتراست کافی + accent)."""
    cfg = settings.PALETTE_CONFIG
    colors = extract_palette(logo, cfg["num_colors"])

    if not colors:
        fg = color_utils.hex_to_rgb(cfg["fallback_foreground"])
        bg = color_utils.hex_to_rgb(cfg["fallback_background"])
        return QRPalette(
            foreground=fg,
            background=bg,
            accent=fg,
            contrast_ratio=color_utils.contrast_ratio(fg, bg),
            source_colors=[],
        )

    fg, bg, ratio = color_utils.choose_best_pair(
        colors,
        min_contrast=cfg["min_contrast_ratio"],
        fg_max_luminance=cfg["foreground_max_luminance"],
        bg_min_luminance=cfg["background_min_luminance"],
        fallback_fg=color_utils.hex_to_rgb(cfg["fallback_foreground"]),
        fallback_bg=color_utils.hex_to_rgb(cfg["fallback_background"]),
    )

    # accent: اولین رنگ غالب غیر از fg و bg
    accent = fg
    for c in colors:
        if c != fg and c != bg:
            accent = c
            break

    return QRPalette(
        foreground=fg,
        background=bg,
        accent=accent,
        contrast_ratio=ratio,
        source_colors=colors,
    )
