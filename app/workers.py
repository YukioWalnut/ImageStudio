from PySide6.QtCore import QThread, Signal
from app.engines.upscaler import upscale_image
from app.engines.converter import convert_image

class UpscaleWorker(QThread):
    progress = Signal(int)
    status = Signal(str)
    finished_ok = Signal(str)
    failed = Signal(str)
    def __init__(self, src, dst):
        super().__init__(); self.src=src; self.dst=dst
    def run(self):
        try:
            self.status.emit("بارگذاری مدل هوش مصنوعی؛ اجرای نخست ممکن است به دانلود مدل نیاز داشته باشد.")
            upscale_image(self.src, self.dst, self.progress.emit, self.status.emit)
            self.finished_ok.emit(self.dst)
        except Exception as e: self.failed.emit(str(e))

class ConvertWorker(QThread):
    progress = Signal(int)
    status = Signal(str)
    finished_ok = Signal(str)
    failed = Signal(str)
    def __init__(self, src, dst, fmt, metadata):
        super().__init__(); self.src=src; self.dst=dst; self.fmt=fmt; self.metadata=metadata
    def run(self):
        try:
            convert_image(self.src, self.dst, self.fmt, self.metadata, self.progress.emit, self.status.emit)
            self.finished_ok.emit(self.dst)
        except Exception as e: self.failed.emit(str(e))
