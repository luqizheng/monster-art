import numpy as np, os
from PIL import Image, ImageDraw

G   = r"D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-04\validation\godot"
R2  = r"D:\kudi-godot\doubao-harness\shots-r2"
R2M = r"D:\kudi-godot\doubao-harness\shots-r2-m"

def lum(a): return 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]
def stats(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32); l = lum(a)
    return l.mean(), l.std(), a

rows = [
    ("A - hand-painted reference", {"z0.3125": f"{G}/A-z0.3125.png", "z1": f"{G}/A-z1.0000.png", "z4": f"{G}/A-z4.0000.png"}),
    ("R2 - sat 0.85 (submitted)",   {"z0.3125": f"{R2}/R2-z0.3125.png", "z1": f"{R2}/R2-z1.0000.png", "z4": f"{R2}/R2-z4.0000.png"}),
    ("R2M - sat 0.78 (variant)",    {"z0.3125": f"{R2M}/R2M-R2-z0.3125.png", "z1": f"{R2M}/R2M-R2-z1.0000.png", "z4": f"{R2M}/R2M-R2-z4.0000.png"}),
]
zoomlabels = {"z0.3125": "world default 0.3125", "z1": "1:1", "z4": "max zoom 4x"}

for z in ("z0.3125", "z1", "z4"):
    W, H = 640, 360
    canvas = Image.new("RGB", (W*3 + 32, H + 40), (18,18,20))
    dr = ImageDraw.Draw(canvas)
    for i, (name, d) in enumerate(rows):
        im = Image.open(d[z]).convert("RGB")
        im.resize((W, H), Image.LANCZOS)
        canvas.paste(im, (8 + i*(W+8), 32))
        dr.text((10 + i*(W+8), 10), name + "   " + zoomlabels[z], fill=(235,235,235))
    canvas.save(f"{R2M}/cmp-sat-{z}.png")
    print("saved cmp-sat-%s.png" % z)

print("--- luma ---")
for name, d in rows:
    for z in ("z0.3125", "z1", "z4"):
        m, s, a = stats(d[z])
        print(f"{name.split()[0]:8s} {z:8s} mean={m:6.1f} sd={s:5.2f}  sat(mean chroma)={ (a.max(axis=2)-a.min(axis=2)).mean():.0f}")
