# -*- coding: utf-8 -*-
"""P1c 太阳/阴影方向与长度修订（demo 实测）：归档截图 + 对比图 + 统计（CANDIDATE）。"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p1c-light-harness\shots"
OLD = os.path.join(ROOT, "validation", "godot", "p1-rock-soil")
OUT = os.path.join(ROOT, "validation", "godot", "p1c-light")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-{k}.png"), os.path.join(OUT, f"m8-p1c-{k}.png"))

REF = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
W, H = 420, 300
demo = Image.open(REF).convert("RGB").crop((150, 120, 150 + W, 120 + H))
old = Image.open(os.path.join(OLD, "m8-p1b-maxzoom-grass.png")).convert("RGB").crop((180, 20, 180 + W, 20 + H))
new = Image.open(os.path.join(OUT, "m8-p1c-maxzoom-grass.png")).convert("RGB").crop((180, 20, 180 + W, 20 + H))
sheet = Image.new("RGB", (W * 3 + 40, H + 40), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, (lb, im) in enumerate([("DEMO ref (1:1): sun upper-left, shadow to lower-right ~55deg, len ~0.5-0.6 crown", demo),
                              ("OLD harness: shadow offset (4,6)px * s — too short", old),
                              ("NEW P1c: shadow offset (0.46,0.63)*half-canvas — demo-matched", new)]):
    x = 10 + i * (W + 10)
    d.text((x, 6), lb[:78], fill=(240, 240, 240))
    sheet.paste(im, (x, 26))
sheet.save(os.path.join(OUT, "p1c-shadow-compare-sheet.png"))

stats = {"schema": "p1c-light-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64", "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in",
         "harness": "D:/kudi-godot/map-pilot05-p1c-light-harness (copy of p1b harness; only shadow offset changed)",
         "harness_snapshot": "harness/godot-harness-p1c-light/",
         "change": "sprite drop shadow offset Vector2(4.0, 6.0)*s -> Vector2(0.46, 0.63)*half_canvas*s (pixel-space ~ (16,22) px for 64px crown, matching demo 1:1 measurement)",
         "demo_measurement": {"method": "angular luma profile ring 27-48px around isolated trees (617,430) & (370,300) in 1942x1214 ref",
                              "shadow_peak_direction_screen_deg": "45-75 (down-right); vector approx (+0.57,+0.82)",
                              "light_direction": "from upper-left (opposite of shadow)",
                              "shadow_offset_px_at_crown_56": [15, 21],
                              "shadow_length_ratio_of_crown": "~0.5-0.6",
                              "camera_tilt_estimate": "~30-35 deg off vertical (pitch 55-60 deg from horizontal), trunk & south wall visible; orthographic-ish"},
         "placed": 770, "texture_mem_bytes": 92872192,
         "draw_calls": {"map-fit": 660, "out-2x": 180, "maxzoom-grass": 72, "maxzoom-soil-boundary": 48, "maxzoom-rock-boundary": 25},
         "avg_frame_ms": {"map-fit": 8.1, "out-2x": 6.6, "maxzoom-grass": 6.667, "maxzoom-soil-boundary": 6.6, "maxzoom-rock-boundary": 6.5}}
json.dump(stats, open(os.path.join(OUT, "p1c-light-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("archived", sorted(os.listdir(OUT)))