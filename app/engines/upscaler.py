from pathlib import Path
import urllib.request
import numpy as np
from PIL import Image
import torch

MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"
MODEL_DIR = Path.home() / ".image_studio" / "models"
MODEL_PATH = MODEL_DIR / "RealESRGAN_x4plus.pth"

def get_model(status):
    try:
        from basicsr.archs.rrdbnet_arch import RRDBNet
    except Exception as exc:
        raise RuntimeError("کتابخانه BasicSR نصب نیست یا بارگذاری آن ناموفق است. requirements-ai.txt را نصب کنید.") from exc
    if not MODEL_PATH.exists():
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        status("در حال دریافت مدل Real-ESRGAN (حدود ۶۷ مگابایت)...")
        try:
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        except Exception as exc:
            raise RuntimeError(f"دانلود مدل ناموفق بود: {exc}") from exc
    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(str(MODEL_PATH), map_location="cpu")
    state = checkpoint.get("params_ema", checkpoint.get("params", checkpoint))
    model.load_state_dict(state, strict=True)
    model.eval().to(device)
    return model, device

def upscale_image(src, dst, progress=lambda x:None, status=lambda x:None, tile=256, tile_pad=16):
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("OpenCV نصب نیست.") from exc
    model, device = get_model(status)
    status("در حال آماده‌سازی تصویر...")
    image = Image.open(src)
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "transparency" in image.info else "RGB")
    has_alpha = image.mode == "RGBA"
    alpha = np.array(image.getchannel("A")) if has_alpha else None
    rgb = np.array(image.convert("RGB"))
    h, w = rgb.shape[:2]
    # Reflect padding helps avoid edge artifacts on very small images.
    scale = 4
    output = np.zeros((h*scale, w*scale, 3), dtype=np.uint8)
    total = ((h + tile - 1)//tile) * ((w + tile - 1)//tile)
    done = 0
    with torch.no_grad():
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                y0=max(0,y-tile_pad); x0=max(0,x-tile_pad)
                y1=min(h,y+tile+tile_pad); x1=min(w,x+tile+tile_pad)
                patch=rgb[y0:y1,x0:x1]
                tensor=torch.from_numpy(patch.astype(np.float32)/255.).permute(2,0,1).unsqueeze(0).to(device)
                pred=model(tensor).clamp(0,1)
                pred=pred.squeeze(0).permute(1,2,0).cpu().numpy()
                pred=np.clip(pred*255,0,255).astype(np.uint8)
                # Crop away the padded inference border to avoid tile seams.
                cy=(y-y0)*scale; cx=(x-x0)*scale
                ch=min(tile,h-y)*scale; cw=min(tile,w-x)*scale
                output[y*scale:(y*scale)+ch, x*scale:(x*scale)+cw] = pred[cy:cy+ch,cx:cx+cw]
                done += 1; progress(int(done*90/total))
    result=Image.fromarray(output, "RGB")
    if alpha is not None:
        a=Image.fromarray(alpha).resize((w*4,h*4),Image.Resampling.LANCZOS)
        result.putalpha(a)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    result.save(dst, format="PNG")
    progress(100); status(f"پایان پردازش. ابعاد خروجی: {w*4} × {h*4}")
