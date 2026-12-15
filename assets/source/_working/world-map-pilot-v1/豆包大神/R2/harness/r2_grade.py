import numpy as np, os
from PIL import Image, ImageEnhance

TEX = r"D:\kudi-godot\doubao-harness\tex"

def lum(a): return 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]

def grade(path, sat=0.85, target=118.0, out=None):
    im = Image.open(path).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    a = np.asarray(im).astype(np.float32)
    a += target - lum(a).mean()
    a = np.clip(a, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(out or path)
    print(f"{os.path.basename(out or path)}: mean={lum(a.astype(np.float32)).mean():.1f} sd={lum(a.astype(np.float32)).std():.2f}")

grade(os.path.join(TEX, "r2b-detail-2048.png"), 0.85, 118.0, os.path.join(TEX, "r2-g-detail-2048.png"))
grade(os.path.join(TEX, "r2b-base-4096x2304.png"), 0.85, 118.0, os.path.join(TEX, "r2-g-base-4096x2304.png"))
Image.open(os.path.join(TEX, "r2-g-detail-2048.png")).crop((300, 300, 1324, 1324)).save(os.path.join(TEX, "r2-g-crop.png"))
