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


def test_sanitize_filename_dots_and_spaces_safe():
    # B8: نقطه و فاصله انتهایی باید حذف شوند
    assert file_utils.sanitize_filename("..", max_length=30) == "link"
    assert file_utils.sanitize_filename("foo.", max_length=30) == "foo"
    assert file_utils.sanitize_filename(".bar", max_length=30) == "bar"
    assert file_utils.sanitize_filename("foo bar ", max_length=30) == "foo bar"


def test_sanitize_filename_strips_control_chars():
    # B8: کاراکترهای کنترلی باید حذف شوند (نه جایگزین)
    assert file_utils.sanitize_filename("\x00abc", max_length=30) == "abc"


def test_sanitize_filename_non_positive_max_length_safe():
    # B9: max_length نامعتبر (صفر/منفی) باید نام امن و غیرخالی بسازد (نه رشته عجیب/خالی)
    assert file_utils.sanitize_filename("abc", max_length=0) == "abc"
    assert file_utils.sanitize_filename("abc", max_length=-1) == "abc"
    # باز هم خروجی هیچ‌وقت خالی نیست
    assert file_utils.sanitize_filename("///", max_length=0) == "___"


def test_build_auto_filename_exact():
    # B10: نام دقیق و قابل پیش‌بینی
    ts = datetime(2026, 12, 9, 8, 30, 0)
    link = "https://example.com/verylong"
    name = file_utils.build_auto_filename(link, ts)
    assert name == f"QR_{file_utils.sanitize_filename(link, 30)}_20261209_083000.png"


def test_build_auto_filename_link_part_respects_max_length():
    # B10: بخش لینک دقیقاً ≤ 30 کاراکتر
    ts = datetime(2026, 12, 9, 8, 30, 0)
    link = "https://example.com/verylong"
    name = file_utils.build_auto_filename(link, ts)
    link_part = name[len("QR_"):-len("_20261209_083000.png")]
    assert len(link_part) <= 30


def test_get_default_save_path_returns_str():
    assert isinstance(file_utils.get_default_save_path(), str)


def test_default_save_file_name_has_png_and_timestamp():
    name = file_utils.default_save_file_name()
    assert name.startswith("qrcode_")
    assert name.endswith(".png")
