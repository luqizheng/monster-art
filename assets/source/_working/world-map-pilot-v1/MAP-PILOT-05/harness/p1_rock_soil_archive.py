# -*- coding: utf-8 -*-
"""P1b 裸岩/裸土细节层 2048 比例修订：引擎截图归档 + 对比图 + 统计（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p1b-m8-harness\shots"
OLD_DIR = os.path.join(ROOT, "validation", "godot", "p1-grass")
OUT = os.path.join(ROOT, "validation", "godot", "p1-rock-soil")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-{k}.png"), os.path.join(OUT, f"m8-p1b-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 对比图：岩 / 土 各 old vs new（1:1 crop 512×288 + 2× 局部）
pairs = [
    ("ROCK boundary", os.path.join(OLD_DIR, "m8-p1-maxzoom-rock-boundary.png"), os.path.join(OUT, "m8-p1b-maxzoom-rock-boundary.png"), (0, 0, 512, 288)),
    ("SOIL boundary", os.path.join(OLD_DIR, "m8-p1-maxzoom-soil-boundary.png"), os.path.join(OUT, "m8-p1b-maxzoom-soil-boundary.png"), (0, 192, 512, 480)),
]
cw, ch = 512, 288
sheet = Image.new("RGB", (cw * 2 + 30, 28 + 2 * (ch + 30 + 288 + 30)), (24, 24, 24))
d = ImageDraw.Draw(sheet)
y = 8
for title, po, pn, box in pairs:
    io = Image.open(po).convert("RGB").crop(box); im = Image.open(pn).convert("RGB").crop(box)
    d.text((10, y), f"{title} — OLD (1024 detail, 2 world px/texel)  1:1", fill=(240, 240, 240))
    d.text((cw + 20, y), f"{title} — NEW (2048 detail, 1 world px/texel)  1:1", fill=(240, 240, 240))
    sheet.paste(io, (10, y + 16)); sheet.paste(im, (cw + 20, y + 16))
    y2 = y + 16 + ch + 4
    d.text((10, y2), "2x local crop", fill=(200, 200, 200)); d.text((cw + 20, y2), "2x local crop", fill=(200, 200, 200))
    z = (96, 64, 240, 208)
    sheet.paste(io.crop(z).resize((288, 288), Image.LANCZOS), (10, y2 + 14))
    sheet.paste(im.crop(z).resize((288, 288), Image.LANCZOS), (cw + 20, y2 + 14))
    y = y2 + 14 + 288 + 10
sheet.save(os.path.join(OUT, "p1b-rock-soil-compare-sheet.png"))

# 2) 总览拼图
def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))

stack([os.path.join(OUT, f"m8-p1b-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p1b-overview-sheet.png", "P1b rock + soil detail 2048² @ tile 2048 (1 texel = 1 world px) — overview")
stack([os.path.join(OUT, f"m8-p1b-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"], "m8-p1b-maxzoom-sheet.png",
      "P1b rock + soil detail 2048² — max zoom-in (zoom 1.0 = game max zoom-in)")

# 3) stats
stats = {"schema": "p1b-rock-soil-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64", "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p1b-m8-harness (copy of p1-m8-harness + P1b rock/soil details; P1 grass + crowns 60-68 px kept)",
         "harness_snapshot": "harness/godot-harness-p1b-m8/",
         "placed": 770, "texture_mem_bytes": 92872192,
         "prev_texture_mem_bytes": 67706368,
         "draw_calls": {"map-fit": 660, "out-2x": 177, "maxzoom-grass": 68, "maxzoom-soil-boundary": 47, "maxzoom-rock-boundary": 25},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.533, "maxzoom-grass": 6.6, "maxzoom-soil-boundary": 6.733, "maxzoom-rock-boundary": 6.633},
         "textures": {}}
for rel in ["M3-ROCK/validation/rock-rock_ground_02-detail-2048-candidate.png",
            "T1-TRANSITION/validation/soil-farm_soil-detail-2048-candidate.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p1b-rock-soil-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("archived", sorted(os.listdir(OUT)))
print(json.dumps(stats["textures"], ensure_ascii=False, indent=1))