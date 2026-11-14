# Image Studio — نرم‌افزار افزایش کیفیت و تبدیل فرمت تصویر

نسخه اولیه قابل توسعه برای Windows 10/11 با Python 3.11 و رابط PySide6.

## امکانات

### 1) Image Upscale
- استفاده از مدل Real-ESRGAN x4plus برای بازسازی جزئیات تصویر.
- خروجی با چهار برابر عرض و چهار برابر ارتفاع.
- پشتیبانی از اجرای CPU و CUDA؛ اجرای CPU ممکن است بسیار کند باشد.
- پردازش قطعه‌ای (tile) برای کاهش مصرف حافظه.
- حفظ کانال شفافیت با بزرگ‌نمایی جداگانه آلفا.

مدل در اولین اجرا در مسیر `%USERPROFILE%\.image_studio\models` دانلود می‌شود.

### 2) Format Conversion
- تشخیص فرمت واقعی از طریق decoder و محتوای فایل، نه اعتماد به پسوند.
- تبدیل با Pillow و افزونه‌های فرمت.
- خروجی‌های رایج: PNG, JPEG, WebP, TIFF, BMP, GIF, ICO, TGA, PPM, PGM, PBM.
- خروجی AVIF و HEIF/HEIC در صورت نصب و فعال بودن کدگذار افزونه.
- حفظ EXIF و ICC در صورت امکان.
- حفظ چندفریمی برای GIF/WebP/TIFF در صورت سازگاری مبدا و مقصد.

## نصب و اجرا

1. نصب Python 3.11 (نسخه 64-bit) و فعال کردن گزینه Add Python to PATH.
2. استخراج ZIP در یک مسیر انگلیسی مانند `C:\ImageStudio`.
3. اجرای `run.bat`.
4. نصب PyTorch و BasicSR ممکن است زمان‌بر باشد. برای GPU انویدیا باید نسخه PyTorch/CUDA سازگار با درایور سیستم نصب شود.

نصب دستی:

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-ai.txt
python main.py
```

## ساخت EXE

پس از نصب و اجرای موفق برنامه:

```bat
build.bat
```

فایل‌ها در `dist\ImageStudio\` ساخته می‌شوند. خروجی `--onedir` عمداً انتخاب شده؛ بسته‌بندی PyTorch در یک EXE تکی حجیم و مستعد خطاهای DLL است. کل پوشه dist باید کنار هم باقی بماند.

## ساختار پروژه

```text
ImageStudio/
├── main.py
├── app/
│   ├── __init__.py
│   ├── main_window.py
│   ├── workers.py
│   └── engines/
│       ├── __init__.py
│       ├── upscaler.py
│       └── converter.py
├── requirements.txt
├── requirements-ai.txt
├── run.bat
├── build.bat
└── README_FA.md
```

- `main.py`: نقطه شروع و راه‌اندازی QApplication.
- `app/main_window.py`: تمام صفحات Home، Upscale و Conversion و کنترل‌های UI.
- `app/workers.py`: اجرای پردازش در QThread تا رابط کاربری هنگام کار قفل نشود.
- `app/engines/upscaler.py`: دریافت مدل، انتخاب CPU/GPU، inference و ذخیره خروجی 4×.
- `app/engines/converter.py`: بازکردن، تبدیل، مدیریت شفافیت، متادیتا و چندفریمی.
- `requirements.txt`: رابط کاربری و کتابخانه‌های تصویر.
- `requirements-ai.txt`: موتور AI و وابستگی‌های آن.
- `run.bat`: ساخت محیط مجازی و اجرای برنامه.
- `build.bat`: ساخت نسخه پوشه‌ای EXE با PyInstaller.

## محدودیت‌های فنی مهم

«تمام فرمت‌های تصویر» تعریف بسته و محدودی ندارد. برخی فرمت‌ها مانند RAW دوربین، PSD، SVG، JPEG 2000، تصاویر پزشکی DICOM و فرمت‌های تخصصی به decoder یا encoder مستقل نیاز دارند. این نسخه روی فرمت‌های رایج و افزونه‌های HEIF/AVIF تمرکز دارد؛ پشتیبانی کامل از RAW/PSD/SVG و هر نوع فایل تضمین نشده است.

برای RAW می‌توان `rawpy`، برای SVG می‌توان `CairoSVG` و برای PSD می‌توان `psd-tools` را به‌عنوان افزونه اضافه کرد. SVG ماهیت برداری دارد و باید پیش از ذخیره در فرمت پیکسلی rasterize شود.

همچنین تبدیل به JPEG شفافیت را ناگزیر با پس‌زمینه سفید ترکیب می‌کند. برخی فرمت‌ها متادیتا یا انیمیشن را پشتیبانی نمی‌کنند. حفظ متادیتا نیز به امکانات decoder/encoder و سازگاری مقصد بستگی دارد.

## کیفیت AI

Real-ESRGAN جزئیات را با یادگیری از داده‌های تصویری بازسازی می‌کند؛ این فرایند تخمین هوشمند است و بازیابی قطعی اطلاعاتی که در تصویر ورودی وجود نداشته‌اند نیست. برای تصاویر چهره می‌توان در نسخه بعدی مدل اختصاصی Face Enhancement را به‌صورت انتخابی اضافه کرد.

## عیب‌یابی

- خطای `No module named basicsr`: اجرای `pip install -r requirements-ai.txt` در همان محیط مجازی.
- خطای DLL در Torch: استفاده از Python 3.11 64-bit، نصب Microsoft Visual C++ Redistributable و نصب نسخه سازگار Torch.
- خطای CUDA: ابتدا اجرای CPU را آزمایش کنید یا نسخه Torch متناسب با CUDA نصب‌شده را انتخاب کنید.
- کندی زیاد: اجرای CPU طبیعی است؛ GPU انویدیا با CUDA توصیه می‌شود.
- فرمت AVIF/HEIC در فهرست نیست: افزونه آن نصب نشده یا کدگذار در محیط فعلی فعال نیست.
