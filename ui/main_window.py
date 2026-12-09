"""پنجره اصلی رابط کاربری — فقط چیدمان UI و اتصال به لایه core."""

import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QLineEdit, QMainWindow,
                             QMessageBox, QPushButton, QFileDialog,
                             QVBoxLayout, QWidget)

from config import settings
from core import QRGenerator, QRSaver
from utils import file_utils


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(300, 300, *settings.WINDOW_SIZE)
        self.current_qr_image = None

        self.generator = QRGenerator()
        self.saver = QRSaver()

        self._build_ui()

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        self.link_input = QLineEdit()
        self.link_input.setPlaceholderText("لطفاً لینک مورد نظر را وارد کنید...")
        main_layout.addWidget(self.link_input)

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

        try:
            self.current_qr_image = self.generator.generate(link)
            pixmap = self._image_to_pixmap(self.current_qr_image)
            self.qr_label.setPixmap(pixmap)
            self.save_btn.setEnabled(True)
            self.save_auto_btn.setEnabled(True)
            self.show_message("✅ QR کد با موفقیت تولید شد! حالا می‌توانید ذخیره کنید.", settings.COLOR_SUCCESS)
        except Exception as e:
            self.show_message(f"❌ خطا در تولید QR: {e}", settings.COLOR_ERROR)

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
        reply = QMessageBox.question(
            self, "موفقیت",
            f"فایل در {file_path} ذخیره شد.\nآیا می‌خواهید محل ذخیره را باز کنید؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            os.startfile(os.path.dirname(file_path))

    # --- پیام ---
    def show_message(self, message: str, color: str):
        self.message_label.setText(message)
        self.message_label.setStyleSheet(f"color: {color};")
        QTimer.singleShot(settings.MESSAGE_TIMEOUT_MS, lambda: self.message_label.setText(""))
