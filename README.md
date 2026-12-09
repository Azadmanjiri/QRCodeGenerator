# 📷 QR Code Generator

نرم‌افزار دسکتاپی ساده برای تولید و ذخیره‌سازی QR Code با رابط گرافیکی (PyQt6).
پروژه با ساختار ماژولار و تفکیک مسئولیت‌ها (Separation of Concerns) پیاده‌سازی شده است.

---

## 📁 ساختار پروژه

```
QRcode/
├── main.py                # فقط نقطه ورود (Entry Point)
├── requirements.txt       # وابستگی‌ها
│
├── core/                  # منطق تجاری (بدون Qt)
│   ├── __init__.py
│   ├── qr_generator.py    # تولید QR Code
│   └── qr_saver.py        # ذخیره‌سازی فایل
│
├── ui/                    # لایه رابط کاربری (Presentation)
│   ├── __init__.py
│   ├── main_window.py     # پنجره اصلی
│   └── widgets/
│       └── __init__.py
│
├── config/                # تنظیمات و ثابت‌ها
│   ├── __init__.py
│   └── settings.py
│
├── utils/                 # ابزارهای کمکی (توابع خالص)
│   ├── __init__.py
│   └── file_utils.py
│
└── tests/                 # تست‌ها
    ├── __init__.py
    ├── test_qr_generator.py
    ├── test_qr_saver.py
    └── test_file_utils.py
```

---

## 🚀 نصب و اجرا

```bash
pip install -r requirements.txt
python main.py
```

---

## 🧪 اجرای تست‌ها

```bash
pytest tests/ -v
```

---

## 🧩 معماری

- **`core/`**: منطق خالص تولید و ذخیره؛ **هیچ وابستگی به `PyQt6` ندارد**.
- **`ui/`**: فقط چیدمان و ارتباط با کاربر؛ منطق تولید/ذخیره را به `core` واگذار می‌کند.
- **`config/`**: تمام ثابت‌ها و تنظیمات در یکجا.
- **`utils/`**: توابع خالص و قابل‌تست.

---

## 💡 توسعه آینده

- **افزودن لوگو به مرکز QR** → فقط `core/qr_generator.py` تغییر می‌کند.
- **پشتیبانی از فرمت‌های SVG/JPEG** → فقط `core/qr_saver.py`.
- **تغییر رنگ QR** → افزودن پارامتر به `QRGenerator.generate`.
- **بین‌المللی‌سازی (i18n)** → انتقال رشته‌ها به `config/strings.py`.
- **تم تاریک** → افزودن به `config/settings.py` و اعمال در `ui/`.
