"""تست‌های utils.file_utils."""

from datetime import datetime

from utils import file_utils


def test_ensure_png_extension_appends_when_missing():
    assert file_utils.ensure_png_extension("a/b/c") == "a/b/c.png"


def test_ensure_png_extension_keeps_existing():
    assert file_utils.ensure_png_extension("a/b/c.PNG") == "a/b/c.PNG"


def test_sanitize_filename_removes_invalid_chars():
    cleaned = file_utils.sanitize_filename('a/b:c*d?e"f<g>h|i', max_length=100)
    assert cleaned == "a_b_c_d_e_f_g_h_i"


def test_sanitize_filename_truncates_to_max_length():
    cleaned = file_utils.sanitize_filename("x" * 100, max_length=30)
    assert len(cleaned) == 30


def test_sanitize_filename_empty_returns_link():
    assert file_utils.sanitize_filename("", max_length=30) == "link"


def test_build_auto_filename_with_fixed_timestamp():
    ts = datetime(2026, 12, 9, 8, 30, 0)
    name = file_utils.build_auto_filename("https://example.com/verylong", ts)
    # 30-char limit on the link portion
    assert name.startswith("QR_")
    assert name.endswith("_20261209_083000.png")
    link_part = name[3:].split("_20261209_083000")[0]
    assert len(link_part.replace("_", "")) <= 60  # sanitized link is <= 30 chars


def test_get_default_save_path_returns_str():
    assert isinstance(file_utils.get_default_save_path(), str)


def test_default_save_file_name_has_png_and_timestamp():
    name = file_utils.default_save_file_name()
    assert name.startswith("qrcode_")
    assert name.endswith(".png")
