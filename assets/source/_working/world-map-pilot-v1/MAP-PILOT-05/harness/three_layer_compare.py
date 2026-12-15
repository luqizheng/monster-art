# -*- coding: utf-8 -*-
"""探针 L：离线统计 two-layer vs three-layer 截图差异与亮度/对比度。

仅记录 harness 实测观感差异；近景层参数（源图降采样、振幅、周期、缩放档位门控）
均为 OPEN，不构成三层组合验证通过。素材 CANDIDATE。
"""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = r"D:\kudi-godot\map-pilot05-three-layer-harness\shots"
OUT_DIR = os.path.join(ROOT, "validation", "godot", "three-layer")
os.makedirs(OUT_DIR, exist_ok=True)

ZOOMS = ["0.3125", "1.0000", "2.0000", "4.0000"]
PERF = {
    "two-layer": {"0.3125": {"draw_calls": 2, "texture_mem_bytes": 62446592, "avg_frame_ms": 8.067},
                  "1.0000": {"draw_calls": 2, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.667},
                  "2.0000": {"draw_calls": 2, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.6},
                  "4.0000": {"draw_calls": 2, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.733}},
    "three-layer": {"0.3125": {"draw_calls": 3, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.733},
                    "1.0000": {"draw_calls": 3, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.6},
                    "2.0000": {"draw_calls": 3, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.6},
                    "4.0000": {"draw_calls": 3, "texture_mem_bytes": 62446592, "avg_frame_ms": 6.6}},
}


def load(label, z):
    return Image.open(os.path.join(SHOTS, f"l-{label}-z{z}.png")).convert("RGB")


def stats(a, b):
    pa, pb = a.load(), b.load()
    w, h = a.size
    mae = 0.0
    maxd = 0
    av, bv = [], []
    for y in range(h):
        for x in range(w):
            ca, cb = pa[x, y], pb[x, y]
            for i in range(3):
                d = abs(ca[i] - cb[i])
                mae += d
                maxd = max(maxd, d)
            av.append(sum(ca) / 3.0)
            bv.append(sum(cb) / 3.0)
    n = len(av)
    am, bm = sum(av) / n, sum(bv) / n
    asym = (sum((v - am) ** 2 for v in av) / n) ** 0.5
    bsym = (sum((v - bm) ** 2 for v in bv) / n) ** 0.5
    return {
        "mae_per_channel": round(mae / (n * 3), 4),
        "max_channel_diff": maxd,
        "two_layer_brightness_mean": round(am, 3),
        "three_layer_brightness_mean": round(bm, 3),
        "brightness_delta": round(bm - am, 3),
        "two_layer_brightness_sd": round(asym, 3),
        "three_layer_brightness_sd": round(bsym, 3),
        "contrast_delta_sd": round(bsym - asym, 3),
    }


result = {}
for z in ZOOMS:
    a, b = load("two-layer", z), load("three-layer", z)
    result[z] = stats(a, b)
    result[z].update(PERF["two-layer"][z])
    result[z]["three_layer"] = PERF["three-layer"][z]

stats_path = os.path.join(OUT_DIR, "three-layer-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

# 对照图：每档上 two-layer / 下 three-layer
w, h = load("two-layer", ZOOMS[0]).size
sheet = Image.new("RGB", (w * 2, (h + 24) * 4 + 24), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, z in enumerate(ZOOMS):
    a, b = load("two-layer", z), load("three-layer", z)
    y = 24 + i * (h + 24)
    sheet.paste(a, (0, y))
    sheet.paste(b, (w, y))
    d.text((6, y - 16), f"z{z} two-layer", fill=(235, 235, 235))
    d.text((w + 6, y - 16), f"z{z} three-layer", fill=(235, 235, 235))
sheet_path = os.path.join(OUT_DIR, "three-layer-comparison.png")
sheet.save(sheet_path)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("sheet:", sheet_path)
