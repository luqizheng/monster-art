# -*- coding: utf-8 -*-
"""P1d 裸土细节尺度再减半（1024-v2 @ tile 1024）：引擎截图归档 + 对比图 + 统计（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p1d-soil-harness\shots"
P1B = os.path.join(ROOT, "validation", "godot", "p1-rock-soil")
OUT = os.path.join(ROOT, "validation", "godot", "p1d-soil")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-{k}.png"), os.path.join(OUT, f"m8-p1d-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 对比图：soil P1b（2048 @ tile 2048）vs P1d（1024-v2 @ tile 1024，土块世界尺度减半）
po = os.path.join(P1B, "m8-p1b-maxzoom-soil-boundary.png")
pn = os.path.join(OUT, "m8-p1d-maxzoom-soil-boundary.png")
box = (0, 0, 560, 576)
io = Image.open(po).convert("RGB").crop(box)
im = Image.open(pn).convert("RGB").crop(box)
ow, oh = io.size
scale = 2
sheet = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, (src, label) in enumerate([(io, "P1b 旧：soil 2048² @ tile 2048（1 texel=1 世界 px）"),
                                  (im, "P1d 新：soil 1024-v2 @ tile 1024（1 texel=1 世界 px，土块世界尺度减半）")]):
    yy = 24 + i * (oh * scale + 24)
    d.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
    sheet.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
sheet.save(os.path.join(OUT, "p1d-soil-compare-sheet.png"))


# 2) 总览拼图
def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p1d-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p1d-overview-sheet.png",
      "P1d soil detail 1024-v2 @ tile 1024 (rock/grass unchanged) — overview")
stack([os.path.join(OUT, f"m8-p1d-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"], "m8-p1d-maxzoom-sheet.png",
      "P1d soil scale halved — max zoom-in (zoom 1.0 = game max zoom-in)")

# 3) stats
stats = {"schema": "p1d-soil-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64", "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p1d-soil-harness (copy of p1c-light-harness; soil detail 1024-v2 @ tile 1024; grass/rock/light unchanged)",
         "harness_snapshot": "harness/godot-harness-p1d-soil/",
         "placed": 770, "texture_mem_bytes": 80289280,
         "prev_texture_mem_bytes": 92872192,
         "draw_calls": {"map-fit": 660, "out-2x": 180, "maxzoom-grass": 72, "maxzoom-soil-boundary": 48, "maxzoom-rock-boundary": 25},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.467, "maxzoom-grass": 6.7, "maxzoom-soil-boundary": 6.633, "maxzoom-rock-boundary": 6.567},
         "textures": {}}
for rel in ["T1-TRANSITION/validation/soil-farm_soil-detail-1024-v2-candidate.png",
            "M3-ROCK/validation/rock-rock_ground_02-detail-2048-candidate.png",
            "M1-SOURCE-LIB/validation/grass-p1-detail-2048-candidate.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p1d-soil-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("archived", sorted(os.listdir(OUT)))
print(json.dumps(stats["textures"], ensure_ascii=False, indent=1))
