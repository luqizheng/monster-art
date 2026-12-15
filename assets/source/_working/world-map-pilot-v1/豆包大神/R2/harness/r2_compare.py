import numpy as np, os
from PIL import Image, ImageDraw

WS = r"C:\Users\leo\AppData\Local\Doubao\User Data\Profile 2\.doubao\agent_mode\workspace\.sessions\38460390366542082\agents\m_0cwrthlsH80"
G  = r"D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-04\validation\godot"
D  = r"D:\kudi-godot\doubao-harness\shots"
R2 = r"D:\kudi-godot\doubao-harness\shots-r2"
OUT = R2

def lum(a): return 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]
def stats(p, label):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    l = lum(a)
    print(f"{label}: mean={l.mean():.1f} sd={l.std():.2f} ({im.size[0]}x{im.size[1]})")
    return l.mean(), l.std()

rows = {
 "A  (hand-painted ref)":   {"z0.3125": f"{G}/A-z0.3125.png", "z1": f"{G}/A-z1.0000.png", "z4": f"{G}/A-z4.0000.png"},
 "G  (G-20261234 seam)":    {"z0.3125": f"{G}/G-z0.3125.png", "z1": f"{G}/G-z1.0000.png", "z4": f"{G}/G-z4.0000.png"},
 "D  (R1 two-layer)":       {"z0.3125": f"{D}/D-z0.3125.png", "z1": f"{D}/D-z1.0000.png", "z4": f"{D}/D-z4.0000.png"},
 "R2 (this round)":         {"z0.3125": f"{R2}/R2-z0.3125.png", "z1": f"{R2}/R2-z1.0000.png", "z4": f"{R2}/R2-z4.0000.png"},
}

for z in ("z0.3125", "z1", "z4"):
    W, H = 640, 360
    canvas = Image.new("RGB", (W*4 + 5*8, H + 40), (18,18,20))
    dr = ImageDraw.Draw(canvas)
    for i, (name, d) in enumerate(rows.items()):
        im = Image.open(d[z]).convert("RGB")
        # 中心裁切后缩放，避免不同视口比例造成偏差
        w, h = im.size
        cw, ch = min(w, int(w*360/640)), min(h, w*360/640)
        cw = int(H*16/9) if w/h > 1.6 else w
        box = ((w-cw)//2, (h-ch)//2, (w-cw)//2+cw, (h-ch)//2+ch)
        im2 = im.crop(box).resize((W, H), Image.LANCZOS)
        canvas.paste(im2, (8 + i*(W+8), 32))
        dr.text((10 + i*(W+8), 10), name, fill=(235,235,235))
    canvas.save(f"{OUT}/cmp-{z}-A-G-D-R2.png")
    print("saved", f"cmp-{z}-A-G-D-R2.png")

print("--- stats ---")
for name, d in rows.items():
    for z in ("z0.3125", "z1", "z4"):
        stats(d[z], f"{name.split()[0]} {z}")
