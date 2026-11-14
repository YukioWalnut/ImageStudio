from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QStackedWidget, QFrame, QComboBox, QProgressBar, QMessageBox,
    QLineEdit, QCheckBox, QScrollArea
)
from app.workers import UpscaleWorker, ConvertWorker
from app.engines.converter import supported_output_formats

STYLE = """
QMainWindow, QWidget { background:#101522; color:#edf2fa; font-family:'Segoe UI'; }
QLabel#muted { color:#9ba8bc; }
QLabel#heading { font-size:25px; font-weight:700; color:#ffffff; }
QLabel#subheading { font-size:13px; color:#aab6c9; }
QFrame#panel { background:#192235; border:1px solid #29364d; border-radius:14px; }
QPushButton { background:#293852; color:#f5f8ff; border:1px solid #3a4d6b; border-radius:9px; padding:11px 16px; font-weight:600; }
QPushButton:hover { background:#354968; }
QPushButton#primary { background:#3978e8; border:0; }
QPushButton#primary:hover { background:#4b89f5; }
QPushButton#nav { text-align:left; padding:14px; background:transparent; border:0; color:#b7c4d8; }
QPushButton#nav:checked { background:#243653; color:#ffffff; border-left:3px solid #5594ff; }
QComboBox, QLineEdit { background:#111a2a; border:1px solid #34445e; border-radius:8px; padding:9px; color:#fff; }
QProgressBar { background:#111a2a; border:0; border-radius:6px; height:12px; text-align:center; }
QProgressBar::chunk { background:#4386f5; border-radius:6px; }
"""

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Studio")
        self.resize(1100, 720)
        self.setMinimumSize(900, 620)
        self.worker = None
        self.input_path = None
        self.setStyleSheet(STYLE)
        base = QWidget()
        self.setCentralWidget(base)
        outer = QHBoxLayout(base)
        outer.setContentsMargins(0,0,0,0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setFixedWidth(225)
        sidebar.setStyleSheet("background:#141c2b; border-right:1px solid #29364d;")
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18,25,18,20)
        brand = QLabel("✦  IMAGE STUDIO")
        brand.setStyleSheet("font-size:18px;font-weight:800;color:white;padding:5px;")
        side.addWidget(brand)
        side.addSpacing(28)
        self.home_btn = QPushButton("⌂   Home")
        self.up_btn = QPushButton("✧   Image Upscale")
        self.conv_btn = QPushButton("⇄   Format Conversion")
        for b in (self.home_btn, self.up_btn, self.conv_btn):
            b.setObjectName("nav")
            b.setCheckable(True)
            side.addWidget(b)
        self.home_btn.clicked.connect(lambda: self.show_page(0))
        self.up_btn.clicked.connect(lambda: self.show_page(1))
        self.conv_btn.clicked.connect(lambda: self.show_page(2))
        side.addStretch()
        foot = QLabel("AI image tools\nVersion 1.0.0")
        foot.setObjectName("muted")
        side.addWidget(foot)
        outer.addWidget(sidebar)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)
        self.stack.addWidget(self.home_page())
        self.stack.addWidget(self.upscale_page())
        self.stack.addWidget(self.convert_page())
        self.show_page(0)

    def panel(self):
        f = QFrame()
        f.setObjectName("panel")
        return f

    def heading(self, title, subtitle):
        box = QVBoxLayout()
        h = QLabel(title); h.setObjectName("heading")
        s = QLabel(subtitle); s.setObjectName("subheading")
        box.addWidget(h); box.addWidget(s)
        return box

    def home_page(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(38,32,38,32); l.setSpacing(22)
        l.addLayout(self.heading("خوش آمدید", "فضای کاری پردازش و بهبود تصاویر"))
        l.addSpacing(8)
        cards = QHBoxLayout(); cards.setSpacing(18)
        for title, desc, symbol, callback in [
            ("Image Upscale", "افزایش ۴ برابری ابعاد همراه با بازسازی جزئیات توسط هوش مصنوعی", "✧", lambda: self.show_page(1)),
            ("Format Conversion", "تبدیل واقعی فرمت تصویر با حفظ ویژگی‌های قابل پشتیبانی", "⇄", lambda: self.show_page(2))
        ]:
            p = self.panel(); p.setMinimumHeight(230)
            pl = QVBoxLayout(p); pl.setContentsMargins(24,24,24,24)
            icon = QLabel(symbol); icon.setStyleSheet("font-size:38px;color:#70aaff;")
            t = QLabel(title); t.setStyleSheet("font-size:19px;font-weight:700;")
            d = QLabel(desc); d.setWordWrap(True); d.setObjectName("muted")
            btn = QPushButton("ورود به بخش  ←"); btn.setObjectName("primary"); btn.clicked.connect(callback)
            pl.addWidget(icon); pl.addWidget(t); pl.addWidget(d); pl.addStretch(); pl.addWidget(btn)
            cards.addWidget(p)
        l.addLayout(cards)
        note = self.panel(); nl = QVBoxLayout(note); nl.setContentsMargins(20,16,20,16)
        nl.addWidget(QLabel("نکته درباره AI Upscale"))
        msg = QLabel("مدل Real-ESRGAN جزئیات بصری را بازسازی می‌کند؛ با این حال جزئیات بازسازی‌شده تخمینی هستند و نمی‌توانند اطلاعات واقعی ثبت‌نشده در تصویر را تضمین کنند.")
        msg.setWordWrap(True); msg.setObjectName("muted"); nl.addWidget(msg)
        l.addWidget(note); l.addStretch()
        return w

    def upscale_page(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(36,30,36,30); l.setSpacing(16)
        l.addLayout(self.heading("Image Upscale", "افزایش کیفیت و ابعاد تصویر با مدل هوش مصنوعی Real-ESRGAN ×4"))
        self.up_input = QLineEdit(); self.up_input.setReadOnly(True); self.up_input.setPlaceholderText("هنوز تصویری انتخاب نشده است")
        row = QHBoxLayout(); row.addWidget(self.up_input,1)
        pick = QPushButton("انتخاب تصویر"); pick.clicked.connect(lambda: self.pick_file(self.up_input))
        row.addWidget(pick); l.addLayout(row)
        self.up_preview = QLabel("پیش‌نمایش تصویر ورودی")
        self.up_preview.setAlignment(Qt.AlignCenter); self.up_preview.setMinimumHeight(260)
        self.up_preview.setStyleSheet("background:#111a2a;border:1px dashed #40516d;border-radius:12px;color:#8998ad;")
        l.addWidget(self.up_preview,1)
        self.up_info = QLabel("خروجی: چهار برابر عرض و ارتفاع تصویر اصلی")
        self.up_info.setObjectName("muted"); l.addWidget(self.up_info)
        self.up_out = QLineEdit(); self.up_out.setPlaceholderText("مسیر ذخیره خروجی (اختیاری؛ مسیر خودکار کنار ورودی)")
        outrow = QHBoxLayout(); outrow.addWidget(self.up_out,1)
        outpick = QPushButton("مسیر خروجی"); outpick.clicked.connect(self.pick_output)
        outrow.addWidget(outpick); l.addLayout(outrow)
        self.up_progress = QProgressBar(); self.up_progress.setValue(0); l.addWidget(self.up_progress)
        self.up_status = QLabel("برای شروع، یک تصویر انتخاب کنید."); self.up_status.setObjectName("muted"); l.addWidget(self.up_status)
        self.up_start = QPushButton("شروع افزایش کیفیت ×4"); self.up_start.setObjectName("primary")
        self.up_start.clicked.connect(self.start_upscale); l.addWidget(self.up_start)
        return w

    def convert_page(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(36,30,36,30); l.setSpacing(16)
        l.addLayout(self.heading("Format Conversion", "تبدیل واقعی محتوای تصویر به فرمت مقصد"))
        self.cv_input = QLineEdit(); self.cv_input.setReadOnly(True); self.cv_input.setPlaceholderText("فایل ورودی را انتخاب کنید")
        row = QHBoxLayout(); row.addWidget(self.cv_input,1)
        b = QPushButton("انتخاب تصویر"); b.clicked.connect(lambda: self.pick_file(self.cv_input)); row.addWidget(b); l.addLayout(row)
        p = self.panel(); pl = QVBoxLayout(p); pl.setContentsMargins(20,18,20,18)
        pl.addWidget(QLabel("فرمت خروجی"))
        self.format_combo = QComboBox(); self.format_combo.addItems(supported_output_formats())
        pl.addWidget(self.format_combo)
        self.keep_meta = QCheckBox("حفظ متادیتا در صورت پشتیبانی فرمت مقصد"); self.keep_meta.setChecked(True); pl.addWidget(self.keep_meta)
        l.addWidget(p)
        self.cv_out = QLineEdit(); self.cv_out.setPlaceholderText("مسیر ذخیره خروجی (اختیاری)")
        orow = QHBoxLayout(); orow.addWidget(self.cv_out,1)
        ob = QPushButton("مسیر خروجی"); ob.clicked.connect(self.pick_convert_output); orow.addWidget(ob); l.addLayout(orow)
        self.cv_progress = QProgressBar(); self.cv_progress.setValue(0); l.addWidget(self.cv_progress)
        self.cv_status = QLabel("فرمت ورودی با محتوای واقعی فایل تشخیص داده می‌شود."); self.cv_status.setObjectName("muted"); l.addWidget(self.cv_status)
        self.cv_start = QPushButton("تبدیل فرمت تصویر"); self.cv_start.setObjectName("primary"); self.cv_start.clicked.connect(self.start_convert); l.addWidget(self.cv_start)
        l.addStretch()
        return w

    def show_page(self, idx):
        self.stack.setCurrentIndex(idx)
        for i,b in enumerate((self.home_btn,self.up_btn,self.conv_btn)): b.setChecked(i==idx)

    def pick_file(self, target):
        path, _ = QFileDialog.getOpenFileName(self, "انتخاب تصویر", "", "Image files (*.*)")
        if path:
            target.setText(path)
            if target is self.up_input:
                pix = QPixmap(path)
                self.up_preview.setPixmap(pix.scaled(self.up_preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.input_path = path
                self.up_info.setText(f"ابعاد ورودی: {pix.width()} × {pix.height()}  |  ابعاد خروجی: {pix.width()*4} × {pix.height()*4}")

    def pick_output(self):
        p, _ = QFileDialog.getSaveFileName(self, "ذخیره خروجی", "upscaled.png", "PNG (*.png)")
        if p: self.up_out.setText(p)

    def pick_convert_output(self):
        fmt = self.format_combo.currentText().lower()
        p, _ = QFileDialog.getSaveFileName(self, "ذخیره خروجی", f"converted.{fmt}", f"{fmt.upper()} (*.{fmt})")
        if p: self.cv_out.setText(p)

    def start_upscale(self):
        src = self.up_input.text().strip()
        if not src: return self.warn("ابتدا تصویر ورودی را انتخاب کنید.")
        out = self.up_out.text().strip() or str(Path(src).with_name(Path(src).stem + "_4x.png"))
        self.up_start.setEnabled(False); self.up_progress.setValue(0)
        self.worker = UpscaleWorker(src, out)
        self.worker.progress.connect(self.up_progress.setValue)
        self.worker.status.connect(self.up_status.setText)
        self.worker.finished_ok.connect(lambda p: self.job_done(self.up_start, self.up_status, f"انجام شد: {p}"))
        self.worker.failed.connect(lambda e: self.job_error(self.up_start, self.up_status, e))
        self.worker.start()

    def start_convert(self):
        src = self.cv_input.text().strip()
        if not src: return self.warn("ابتدا تصویر ورودی را انتخاب کنید.")
        fmt = self.format_combo.currentText().lower()
        out = self.cv_out.text().strip() or str(Path(src).with_name(Path(src).stem + "_converted." + fmt))
        self.cv_start.setEnabled(False); self.cv_progress.setValue(0)
        self.worker = ConvertWorker(src, out, fmt, self.keep_meta.isChecked())
        self.worker.progress.connect(self.cv_progress.setValue)
        self.worker.status.connect(self.cv_status.setText)
        self.worker.finished_ok.connect(lambda p: self.job_done(self.cv_start, self.cv_status, f"تبدیل انجام شد: {p}"))
        self.worker.failed.connect(lambda e: self.job_error(self.cv_start, self.cv_status, e))
        self.worker.start()

    def job_done(self, button, label, message):
        button.setEnabled(True); label.setText(message); QMessageBox.information(self, "پایان عملیات", message)

    def job_error(self, button, label, error):
        button.setEnabled(True); label.setText("خطا در پردازش")
        QMessageBox.critical(self, "خطا", str(error))

    def warn(self, msg):
        QMessageBox.warning(self, "توجه", msg)
