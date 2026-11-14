from pathlib import Path
from PIL import Image, ImageSequence, ImageOps
import os

# Optional decoders/encoders are activated when their packages are installed.
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception: pass
try:
    import pillow_avif
except Exception: pass

FORMATS = ["png","jpg","webp","tiff","bmp","gif","ico","tga","ppm","pgm","pbm","avif","heic","heif"]

def supported_output_formats():
    # This list includes common Pillow formats plus optional plugin formats.
    from PIL import Image
    extensions = Image.registered_extensions()
    out=[]
    for fmt in FORMATS:
        if fmt in ("avif", "heic", "heif"):
            if fmt == "avif" and ".avif" in extensions: out.append(fmt)
            elif fmt in ("heic", "heif") and (".heic" in extensions or ".heif" in extensions): out.append(fmt)
        else: out.append(fmt)
    return out

def _format_name(fmt):
    return {"jpg":"JPEG","tif":"TIFF","heic":"HEIF","heif":"HEIF"}.get(fmt.lower(),fmt.upper())

def convert_image(src, dst, output_format, preserve_metadata=True, progress=lambda x:None, status=lambda x:None):
    fmt=output_format.lower().lstrip(".")
    target=_format_name(fmt)
    status("تشخیص و خواندن محتوای واقعی تصویر...")
    try:
        im=Image.open(src)
        im.seek(0)
        im.load()
    except Exception as exc:
        raise RuntimeError(f"خواندن تصویر ناموفق بود. ممکن است فرمت ورودی به افزونه اختیاری نیاز داشته باشد: {exc}")
    info=dict(im.info) if preserve_metadata else {}
    frames=[]
    is_animated=getattr(im,"n_frames",1)>1
    if is_animated and fmt in ("gif","webp","tiff"):
        total=im.n_frames
        for i, frame in enumerate(ImageSequence.Iterator(im)):
            frames.append(ImageOps.exif_transpose(frame.copy()))
            progress(int((i+1)*65/total))
    else:
        frames=[ImageOps.exif_transpose(im.copy())]
        progress(65)
    # Formats without alpha are composited on white rather than silently losing pixels.
    supports_alpha=fmt in ("png","webp","tiff","gif","ico","tga","avif","heic","heif")
    def prepare(frame):
        if supports_alpha:
            return frame.convert("RGBA") if frame.mode in ("RGBA","LA","P") else frame.convert("RGB")
        if frame.mode in ("RGBA","LA") or (frame.mode=="P" and "transparency" in frame.info):
            rgba=frame.convert("RGBA")
            bg=Image.new("RGB",rgba.size,(255,255,255)); bg.paste(rgba,mask=rgba.getchannel("A"))
            return bg
        return frame.convert("RGB") if frame.mode not in ("RGB","L","1") else frame
    frames=[prepare(f) for f in frames]
    Path(dst).parent.mkdir(parents=True,exist_ok=True)
    save_args={}
    if preserve_metadata:
        if "exif" in info: save_args["exif"]=info["exif"]
        if "icc_profile" in info: save_args["icc_profile"]=info["icc_profile"]
    if len(frames)>1 and fmt in ("gif","webp","tiff"):
        durations=info.get("duration",100)
        save_args["save_all"]=True
        save_args["append_images"]=frames[1:]
        save_args["duration"]=durations
        save_args["loop"]=info.get("loop",0)
        if fmt=="gif": save_args["disposal"]=2
    if fmt=="jpeg": save_args["quality"]=95; save_args["subsampling"]=0
    if fmt=="webp": save_args["quality"]=95; save_args["method"]=6
    if fmt=="png": save_args["optimize"]=True
    try:
        frames[0].save(dst,format=target,**save_args)
    except Exception as exc:
        raise RuntimeError(f"کدگذار {target} در این نصب موجود نیست یا این فرمت/حالت را پشتیبانی نمی‌کند: {exc}")
    progress(100); status(f"تبدیل واقعی به {target} انجام شد.")
