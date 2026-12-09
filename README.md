<div align="center">

# 📷 QR Code Generator

**A desktop QR Code generator built with PyQt6 — with logo embedding and smart, contrast-aware coloring.**

[English](README.md) · [فارسی](README.fa.md)

[![Python](https://img.shields.io/badge/Python-3.14%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52)](https://pypi.org/project/PyQt6/)
[![Tests](https://img.shields.io/badge/tests-64%20passed-brightgreen)](#-tests)
[![Lint](https://img.shields.io/badge/code%20style-Ruff-1D3557)](https://docs.astral.sh/ruff/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](#-installation)

</div>

---

## ✨ Features

- 🔗 **Generate QR codes** from any link or text
- 🖼️ **Embed a custom logo** in the center (PNG, JPG, JPEG, BMP, GIF) — with automatic error-correction upgrade to level `H` for scan reliability
- 🎨 **Smart color palette**: extracts dominant colors from your logo and picks a foreground/background pair with **WCAG 2.1 contrast ≥ 4.5**, so the result is both beautiful and scannable
- 🎛️ **Three color modes**: `auto` (from logo) · `classic` (black/white) · `custom` (pick your own colors)
- 💾 **Two save modes**: manual save dialog, or **auto-save** with a sanitized timestamped filename (`QR_<link>_<YYYYmmdd_HHMMSS>.png`)
- 📁 Optional **"open folder after save"** prompt — portable across Windows / macOS / Linux
- 🧩 **Clean layered architecture**: business logic (`core/`) has **zero Qt dependency** and is fully unit-tested
- 📦 Packaged as a standalone **Windows `.exe`** via PyInstaller

---

## 🚀 Installation

Requires **Python 3.10+** (developed on 3.14).

```bash
git clone https://github.com/Azadmanjiri/QRCodeGenerator.git
cd QRcode
pip install -r requirements.txt
```

**Dependencies:** `PyQt6` · `qrcode[pil]` · `Pillow` · `pytest`

---

## ▶️ Usage

```bash
python main.py
```

**Workflow:**

1. Enter a link or text
2. *(Optional)* pick a logo and a color mode
3. Click **«Generate QR Code»**
4. Save manually, or auto-save with a timestamped filename

> The UI is currently available in **Persian (Farsi)** — i18n support is on the [roadmap](#-roadmap).

---

## 🧪 Tests

```bash
pytest tests/ -v
```

**64 tests, all passing** — covering QR generation, saving, logo embedding, WCAG color math, palette extraction, and filename sanitizing.

---

## 📦 Building a Standalone Executable

```bash
pyinstaller QRCodeGenerator.spec
```

Output: `dist/QRCodeGenerator.exe` (~55 MB, windowed, no console).

---

## 🧩 Architecture

Strict **Separation of Concerns** — every layer has one job:

| Layer | Responsibility | Qt dependency |
|---|---|---|
| `core/` | Business logic: QR generation & saving | ❌ None |
| `ui/` | Presentation only; delegates all logic to `core/` | ✅ PyQt6 |
| `config/` | Every constant and tunable setting in one place | ❌ None |
| `utils/` | Pure, independently testable helper functions | ❌ None |

```
QRcode/
├── main.py                # Sole entry point
├── requirements.txt       # Dependencies
│
├── core/                  # Business logic (no Qt)
│   ├── qr_generator.py    # QR generation, color resolution, logo compositing
│   └── qr_saver.py        # PNG saving, auto-filename logic
│
├── ui/                    # Presentation layer
│   ├── main_window.py     # Main window
│   └── widgets/           # Reserved for future widgets
│
├── config/
│   └── settings.py        # All constants & tunable settings
│
├── utils/                 # Pure helper functions
│   ├── file_utils.py      # Filename sanitizing, default paths
│   ├── image_utils.py     # Logo loading & embedding
│   ├── color_utils.py     # WCAG luminance/contrast, best-pair selection
│   └── palette_extractor.py  # Median-cut palette extraction
│
└── tests/                 # 64 pytest tests
```

---

## 🖼️ Logo Embedding

1. Click **«🖼️ Select Logo»** and pick an image
2. Preview it — use **«❌ Remove Logo»** to clear it
3. Click **«Generate QR Code»** — the logo is composited into the center

**Technical notes:**

- Error correction is automatically upgraded to **`H` (High)** whenever a logo is present, so scanning stays reliable
- Default logo size is **~20%** of QR width with a **~5%** white border (tunable via `LOGO_CONFIG`)
- Aspect ratio is preserved (`ImageOps.contain`); PNG transparency is kept
- Final output is RGB (a transparent background confuses scanners)

**Scanning warnings:**

- Logos larger than ~20% of the QR width may hurt scannability — always test with a real phone if you raise `max_ratio`
- Transparent logos on dark backgrounds should be verified with a real scanner

---

## 🎨 Smart Color Palette

When a logo is selected, the app extracts its dominant colors and chooses module/background colors with **WCAG ≥ 4.5** contrast — pretty *and* scannable.

| Mode | Behavior |
|---|---|
| **Auto** | Colors extracted from the logo (falls back to classic if no logo) |
| **Classic** | Black on white (even with a logo) |
| **Custom** | Pick module & background colors via a color dialog |

**Scannability notes:**

- Avoid very light module colors (contrast < 4.5 hurts scanning)
- Background must be lighter than the modules
- Fully transparent logo pixels are ignored during palette extraction (composited onto white)
- If the logo palette can't reach sufficient contrast, it falls back to black/white automatically

**Tuning:** all values live in `PALETTE_CONFIG` in `config/settings.py` (color count, quantize size, contrast threshold, luminance bounds, fallbacks).

---

## ⚙️ Configuration

All settings are centralized in [`config/settings.py`](config/settings.py):

| Setting | What it controls |
|---|---|
| `QR_CONFIG` | Version (auto-fit), error correction, box size, border, default colors |
| `LOGO_CONFIG` | Logo size ratio, border ratio, forced EC level, allowed extensions |
| `PALETTE_CONFIG` | Auto-palette toggle, color count, contrast threshold, luminance bounds |
| `COLOR_MODES` / `DEFAULT_COLOR_MODE` | Choices offered in the UI |
| UI toggles | `ASK_OPEN_FOLDER`, `WINDOW_SIZE`, `DISPLAY_SIZE`, `MESSAGE_TIMEOUT_MS`, `DEFAULT_SAVE_DIR` |

---

## 🗺️ Roadmap

**Near-term:**

- SVG / JPEG export formats → `core/qr_saver.py`
- i18n — move strings to `config/strings.py`
- Dark theme

**Future ideas:**

- Persist last logo path & color mode via `QSettings`
- Drag & drop logo onto the window
- Corner logo placement (not just center)
- Live QR preview (no "Generate" click needed)
- SVG logo support
- Automatic logo background removal
- Gradient modules
- Preset palettes (Material, Tailwind) in the UI
- Auto-detect dark/light logo and pick the optimal mode
- Dot / rounded module styles instead of squares

---

## 📄 License

No license file has been added yet — feel free to open an issue if you'd like to suggest one.
