import numpy as np, os
from PIL import Image, ImageEnhance

TEX = r"D:\kudi-godot\doubao-harness\tex"
def lum(a): return 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]

def grade(src, sat, out):
    im = Image.open(src).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    a = np.asarray(im).astype(np.float32)
    a += 118.0 - lum(a).mean()
    a = np.clip(a, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(out)
    print(f"{os.path.basename(out)} sat={sat}: mean={lum(a.astype(np.float32)).mean():.1f} sd={lum(a.astype(np.float32)).std():.2f}")

grade(os.path.join(TEX, "r2b-detail-2048.png"), 0.78, os.path.join(TEX, "r2-detail-2048-m.png"))
grade(os.path.join(TEX, "r2b-base-4096x2304.png"), 0.78, os.path.join(TEX, "r2-base-4096x2304-m.png"))
Image.open(os.path.join(TEX, "r2-detail-2048-m.png")).crop((300,300,1324,1324)).save(os.path.join(TEX, "r2-m-crop.png"))
