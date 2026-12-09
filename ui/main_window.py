"""پنجره اصلی رابط کاربری — فقط چیدمان UI و اتصال به لایه core."""

import os
import subprocess
import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from config import settings
from core import QRGenerator, QRSaver
from utils import color_utils, file_utils, image_utils, palette_extractor


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(300, 300, *settings.WINDOW_SIZE)
        self.current_qr_image = None
        self.current_logo_path = None
        self.custom_foreground = None
        self.custom_background = None

        self.generator = QRGenerator()
        self.saver = QRSaver()

        # timer قابل مدیریت برای پیام‌ها؛ start() روی timer فعال، آن را restart می‌کند
        # تا پیام دوم، timer پیام اول را زودتر از موعد پاک نکند.
        self._message_timer = QTimer(self)
        self._message_timer.setSingleShot(True)
        self._message_timer.timeout.connect(lambda: self.message_label.setText(""))

        self._build_ui()

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        self.link_input = QLineEdit()
        self.link_input.setPlaceholderText("لطفاً لینک مورد نظر را وارد کنید...")
        main_layout.addWidget(self.link_input)

        # --- ردیف لوگو ---
        logo_layout = QHBoxLayout()

        self.logo_preview = QLabel()
        self.logo_preview.setFixedSize(*settings.LOGO_PREVIEW_SIZE)
        self.logo_preview.setStyleSheet("border: 1px dashed gray;")
        self.logo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_preview.setText("لوگو")
        logo_layout.addWidget(self.logo_preview)

        self.choose_logo_btn = QPushButton("🖼️ انتخاب لوگو")
        self.choose_logo_btn.clicked.connect(self.choose_logo)
        logo_layout.addWidget(self.choose_logo_btn)

        self.clear_logo_btn = QPushButton("❌ حذف لوگو")
        self.clear_logo_btn.clicked.connect(self.clear_logo)
        self.clear_logo_btn.setEnabled(False)
        logo_layout.addWidget(self.clear_logo_btn)

        main_layout.addLayout(logo_layout)

        # --- ردیف حالت رنگ ---
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("حالت رنگ:"))

        self.color_mode_combo = QComboBox()
        self.color_mode_combo.addItem("خودکار (از لوگو)", "auto")
        self.color_mode_combo.addItem("کلاسیک (مشکی/سفید)", "classic")
        self.color_mode_combo.addItem("دستی", "custom")
        self.color_mode_combo.setCurrentIndex(0)
        self.color_mode_combo.currentIndexChanged.connect(self._on_color_mode_changed)
        color_layout.addWidget(self.color_mode_combo)

        self.custom_color_btn = QPushButton("🎨 انتخاب رنگ‌ها")
        self.custom_color_btn.clicked.connect(self._choose_custom_colors)
        self.custom_color_btn.setEnabled(False)
        color_layout.addWidget(self.custom_color_btn)

        main_layout.addLayout(color_layout)

        self.generate_btn = QPushButton("تولید QR Code")
        self.generate_btn.clicked.connect(self.generate_qr)
        main_layout.addWidget(self.generate_btn)

        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setStyleSheet("border: 1px solid gray; padding: 10px; min-height: 300px;")
        main_layout.addWidget(self.qr_label)

        button_layout = QHBoxLayout()

        self.save_btn = QPushButton("💾 ذخیره QR Code")
        self.save_btn.clicked.connect(self.save_qr)
        self.save_btn.setEnabled(False)
        button_layout.addWidget(self.save_btn)

        self.save_auto_btn = QPushButton("📁 ذخیره خودکار با تاریخ")
        self.save_auto_btn.clicked.connect(self.save_qr_auto)
        self.save_auto_btn.setEnabled(False)
        button_layout.addWidget(self.save_auto_btn)

        main_layout.addLayout(button_layout)

        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setStyleSheet(f"color: {settings.COLOR_SUCCESS};")
        main_layout.addWidget(self.message_label)

    # --- تولید ---
    def generate_qr(self):
        link = self.link_input.text().strip()
        if not link:
            self.show_message("❌ لطفاً یک لینک وارد کنید!", settings.COLOR_ERROR)
            return

        mode = self.color_mode_combo.currentData()
        if mode == "auto" and not self.current_logo_path:
            # بدون لوگو، حالت خودکار قابل اجرا نیست → کلاسیک
            mode = "classic"

        try:
            self.current_qr_image = self.generator.generate(
                link,
                logo_path=self.current_logo_path,
                color_mode=mode,
                custom_foreground=self.custom_foreground,
                custom_background=self.custom_background,
            )
            pixmap = self._image_to_pixmap(self.current_qr_image)
            self.qr_label.setPixmap(pixmap)
            self.save_btn.setEnabled(True)
            self.save_auto_btn.setEnabled(True)
            msg = "✅ QR کد با موفقیت تولید شد! حالا می‌توانید ذخیره کنید."
            if self.current_logo_path:
                msg += " (با لوگو)"
            self.show_message(msg, settings.COLOR_SUCCESS)
        except Exception as e:
            # reset state تا QR قدیمی به‌اشتباهه ذخیره نشود
            self._reset_qr_state()
            self.show_message(f"❌ خطا در تولید QR: {e}", settings.COLOR_ERROR)

    def _reset_qr_state(self):
        self.current_qr_image = None
        self.qr_label.clear()
        self.save_btn.setEnabled(False)
        self.save_auto_btn.setEnabled(False)

    # --- لوگو ---
    def choose_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "انتخاب لوگو", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*)",
        )
        if not file_path:
            return
        try:
            image_utils.load_logo(file_path)  # اعتبارسنجی زودهنگام
            self.current_logo_path = file_path
            pixmap = QPixmap(file_path).scaled(
                *settings.LOGO_PREVIEW_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.logo_preview.setPixmap(pixmap)
            self.clear_logo_btn.setEnabled(True)

            # پیش‌نمایش پالت در حالت خودکار
            if self.color_mode_combo.currentData() == "auto" and settings.PALETTE_CONFIG["enabled"]:
                try:
                    logo = image_utils.load_logo(file_path)
                    palette = palette_extractor.build_qr_palette(logo)
                    fg_hex = color_utils.rgb_to_hex(palette.foreground)
                    bg_hex = color_utils.rgb_to_hex(palette.background)
                    self.show_message(
                        f"✅ لوگو انتخاب شد. پالت: {fg_hex} روی {bg_hex} "
                        f"(کنتراست {palette.contrast_ratio:.1f})",
                        settings.COLOR_SUCCESS,
                    )
                    return
                except Exception:
                    pass
            self.show_message("✅ لوگو انتخاب شد.", settings.COLOR_SUCCESS)
        except Exception as e:
            self.show_message(f"❌ خطا در انتخاب لوگو: {e}", settings.COLOR_ERROR)

    def clear_logo(self):
        self.current_logo_path = None
        self.logo_preview.clear()
        self.logo_preview.setText("لوگو")
        self.clear_logo_btn.setEnabled(False)
        self.show_message("لوگو حذف شد.", settings.COLOR_SUCCESS)

    # --- حالت رنگ ---
    def _on_color_mode_changed(self, index: int):
        mode = self.color_mode_combo.itemData(index)
        self.custom_color_btn.setEnabled(mode == "custom")

    def _choose_custom_colors(self):
        fg = QColorDialog.getColor(title="رنگ QR (ماژول‌ها)", parent=self)
        if not fg.isValid():
            return
        bg = QColorDialog.getColor(title="رنگ پس‌زمینه", parent=self)
        if not bg.isValid():
            return
        self.custom_foreground = fg.name()  # hex
        self.custom_background = bg.name()
        self.show_message("✅ رنگ‌های دستی انتخاب شدند.", settings.COLOR_SUCCESS)

    def _image_to_pixmap(self, image) -> QPixmap:
        data = self.generator.to_png_bytes(image)
        pixmap = QPixmap()
        pixmap.loadFromData(data)
        w, h = settings.DISPLAY_SIZE
        return pixmap.scaled(
            w, h,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    # --- ذخیره ---
    def save_qr(self):
        if self.current_qr_image is None:
            self.show_message("❌ ابتدا یک QR کد تولید کنید!", settings.COLOR_ERROR)
            return

        default_path = os.path.join(file_utils.get_default_save_path(), file_utils.default_save_file_name())
        file_path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره QR Code", default_path,
            "PNG Files (*.png);;All Files (*)",
        )

        if file_path:
            try:
                final_path = self.saver.save_to_path(self.current_qr_image, file_path)
                self.show_message(f"✅ QR کد با موفقیت در {final_path} ذخیره شد!", settings.COLOR_SUCCESS)
                self._ask_open_folder(final_path)
            except Exception as e:
                self.show_message(f"❌ خطا در ذخیره فایل: {e}", settings.COLOR_ERROR)

    def save_qr_auto(self):
        if self.current_qr_image is None:
            self.show_message("❌ ابتدا یک QR کد تولید کنید!", settings.COLOR_ERROR)
            return

        folder_path = QFileDialog.getExistingDirectory(
            self, "انتخاب محل ذخیره", file_utils.get_default_save_path()
        )

        if folder_path:
            try:
                link_text = self.link_input.text().strip()
                final_path = self.saver.save_auto(self.current_qr_image, folder_path, link_text)
                self.show_message(f"✅ QR کد در {final_path} ذخیره شد!", settings.COLOR_SUCCESS)
            except Exception as e:
                self.show_message(f"❌ خطا در ذخیره فایل: {e}", settings.COLOR_ERROR)

    def _ask_open_folder(self, file_path: str):
        if not settings.ASK_OPEN_FOLDER:
            return
        reply = QMessageBox.question(
            self, "موفقیت",
            f"فایل در {file_path} ذخیره شد.\nآیا می‌خواهید محل ذخیره را باز کنید؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._open_folder(os.path.dirname(file_path))

    @staticmethod
    def _open_folder(folder_path: str):
        """باز کردن پوشه به‌صورت portable (ویندوز/مک/لینوکس) با مدیریت خطا."""
        try:
            if sys.platform == "win32":
                os.startfile(folder_path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder_path])
            else:
                subprocess.Popen(["xdg-open", folder_path])
        except OSError:
            # شکست در باز کردن پوشه نباید پیام موفقیت ذخیره را تحت‌الشعاع کند
            pass

    # --- پیام ---
    def show_message(self, message: str, color: str):
        self.message_label.setText(message)
        self.message_label.setStyleSheet(f"color: {color};")
        # restart timer تا پیام‌های پشت‌سرهم، یکدیگر را زود پاک نکنند
        self._message_timer.start(settings.MESSAGE_TIMEOUT_MS)
