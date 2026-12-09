import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout,
                             QWidget, QLineEdit, QPushButton, QLabel,
                             QFileDialog, QHBoxLayout, QMessageBox)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import qrcode
from io import BytesIO
from datetime import datetime


class QRCodeGenerator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(300, 300, 500, 600)
        self.current_qr_image = None  # ذخیره تصویر فعلی

        # ایجاد ویجت مرکزی
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # ایجاد layout اصلی
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # فیلد ورودی لینک
        self.link_input = QLineEdit()
        self.link_input.setPlaceholderText("لطفاً لینک مورد نظر را وارد کنید...")
        main_layout.addWidget(self.link_input)

        # دکمه تولید QR
        self.generate_btn = QPushButton("تولید QR Code")
        self.generate_btn.clicked.connect(self.generate_qr)
        main_layout.addWidget(self.generate_btn)

        # برچسب نمایش QR
        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setStyleSheet("border: 1px solid gray; padding: 10px; min-height: 300px;")
        main_layout.addWidget(self.qr_label)

        # layout برای دکمه‌های ذخیره
        button_layout = QHBoxLayout()

        # دکمه ذخیره
        self.save_btn = QPushButton("💾 ذخیره QR Code")
        self.save_btn.clicked.connect(self.save_qr)
        self.save_btn.setEnabled(False)  # ابتدا غیرفعال
        button_layout.addWidget(self.save_btn)

        # دکمه ذخیره با نام خودکار
        self.save_auto_btn = QPushButton("📁 ذخیره خودکار با تاریخ")
        self.save_auto_btn.clicked.connect(self.save_qr_auto)
        self.save_auto_btn.setEnabled(False)
        button_layout.addWidget(self.save_auto_btn)

        main_layout.addLayout(button_layout)

        # برچسب خطا/پیام
        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setStyleSheet("color: green;")
        main_layout.addWidget(self.message_label)

    def generate_qr(self):
        """تولید QR کد از لینک وارد شده"""
        link = self.link_input.text().strip()

        if not link:
            self.show_message("❌ لطفاً یک لینک وارد کنید!", "red")
            return

        try:
            # ایجاد QR کد
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(link)
            qr.make(fit=True)

            # ساخت تصویر QR
            self.current_qr_image = qr.make_image(fill_color="black", back_color="white")

            # تبدیل به QPixmap برای نمایش
            buffer = BytesIO()
            self.current_qr_image.save(buffer, format="PNG")
            buffer.seek(0)

            pixmap = QPixmap()
            pixmap.loadFromData(buffer.read())

            # تغییر اندازه برای نمایش بهتر
            scaled_pixmap = pixmap.scaled(300, 300,
                                          Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)

            self.qr_label.setPixmap(scaled_pixmap)

            # فعال کردن دکمه‌های ذخیره
            self.save_btn.setEnabled(True)
            self.save_auto_btn.setEnabled(True)

            self.show_message("✅ QR کد با موفقیت تولید شد! حالا می‌توانید ذخیره کنید.", "green")

        except Exception as e:
            self.show_message(f"❌ خطا در تولید QR: {str(e)}", "red")

    def save_qr(self):
        """ذخیره QR کد در مکان دلخواه با نام انتخابی"""
        if self.current_qr_image is None:
            self.show_message("❌ ابتدا یک QR کد تولید کنید!", "red")
            return

        # باز کردن دیالوگ انتخاب محل ذخیره
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "ذخیره QR Code",
            os.path.expanduser("~/Desktop") + f"/qrcode_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
            "PNG Files (*.png);;All Files (*)"
        )

        if file_path:
            try:
                # اطمینان از افزودن پسوند png
                if not file_path.lower().endswith('.png'):
                    file_path += '.png'

                self.current_qr_image.save(file_path)
                self.show_message(f"✅ QR کد با موفقیت در {file_path} ذخیره شد!", "green")

                # سوال برای باز کردن محل ذخیره
                reply = QMessageBox.question(self, 'موفقیت',
                                             f"فایل در {file_path} ذخیره شد.\nآیا می‌خواهید محل ذخیره را باز کنید؟",
                                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.Yes:
                    os.startfile(os.path.dirname(file_path))

            except Exception as e:
                self.show_message(f"❌ خطا در ذخیره فایل: {str(e)}", "red")

    def save_qr_auto(self):
        """ذخیره خودکار QR کد با نام مبتنی بر تاریخ در محل انتخاب شده"""
        if self.current_qr_image is None:
            self.show_message("❌ ابتدا یک QR کد تولید کنید!", "red")
            return

        # باز کردن دیالوگ انتخاب پوشه
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "انتخاب محل ذخیره",
            os.path.expanduser("~/Desktop")
        )

        if folder_path:
            try:
                # ایجاد نام فایل بر اساس تاریخ و لینک
                link_text = self.link_input.text().strip()
                # گرفتن 20 کاراکتر اول لینک برای نام فایل
                short_link = link_text[:30].replace('/', '_').replace(':', '_')
                filename = f"QR_{short_link}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                file_path = os.path.join(folder_path, filename)

                self.current_qr_image.save(file_path)
                self.show_message(f"✅ QR کد در {file_path} ذخیره شد!", "green")

            except Exception as e:
                self.show_message(f"❌ خطا در ذخیره فایل: {str(e)}", "red")

    def show_message(self, message, color):
        """نمایش پیام در برنامه"""
        self.message_label.setText(message)
        self.message_label.setStyleSheet(f"color: {color};")
        # پاک کردن پیام بعد از 3 ثانیه
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(3000, lambda: self.message_label.setText(""))


def main():
    app = QApplication(sys.argv)
    window = QRCodeGenerator()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()