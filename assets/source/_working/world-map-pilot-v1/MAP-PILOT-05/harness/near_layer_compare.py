# -*- coding: utf-8 -*-
"""探针 M：离线统计 two-layer vs near-0.25 / near-0.40 截图差异与亮度/对比。

近景源为细节层 2048 LANCZOS 降采样到 512²。仅记录 harness 实测；
近景层源图/振幅/周期/缩放门控仍 OPEN，素材 CANDIDATE。
"""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = r"D:\kudi-godot\map-pilot05-near-layer-harness\shots"
OUT_DIR = os.path.join(ROOT, "validation", "godot", "near-layer")
os.makedirs(OUT_DIR, exist_ok=True)

ZOOMS = ["0.3125", "1.0000", "2.0000", "4.0000"]
PASSES = ["two-layer", "near-0.25", "near-0.40"]
PERF = {
    "two-layer": {"0.3125": {"draw_calls": 2, "texture_mem_bytes": 63495168, "avg_frame_ms": 8.067},
                  "1.0000": {"draw_calls": 2, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.6},
                  "2.0000": {"draw_calls": 2, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.5},
                  "4.0000": {"draw_calls": 2, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.7}},
    "near-0.25": {"0.3125": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 7.067},
                  "1.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.767},
                  "2.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.8},
                  "4.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.6}},
    "near-0.40": {"0.3125": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.867},
                  "1.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.667},
                  "2.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.767},
                  "4.0000": {"draw_calls": 3, "texture_mem_bytes": 63495168, "avg_frame_ms": 6.567}},
}


def load(pass_label, z):
    return Image.open(os.path.join(SHOTS, f"m-{pass_label}-z{z}.png")).convert("RGB")


def stats(ref, img):
    pr, pi = ref.load(), img.load()
    w, h = ref.size
    mae = 0.0
    maxd = 0
    rv, iv = [], []
    for y in range(h):
        for x in range(w):
            cr, ci = pr[x, y], pi[x, y]
            for k in range(3):
                d = abs(cr[k] - ci[k])
                mae += d
                maxd = max(maxd, d)
            rv.append(sum(cr) / 3.0)
            iv.append(sum(ci) / 3.0)
    n = len(rv)
    rm, im = sum(rv) / n, sum(iv) / n
    rs = (sum((v - rm) ** 2 for v in rv) / n) ** 0.5
    ins = (sum((v - im) ** 2 for v in iv) / n) ** 0.5
    return {
        "mae_per_channel": round(mae / (n * 3), 4),
        "max_channel_diff": maxd,
        "ref_brightness_mean": round(rm, 3),
        "img_brightness_mean": round(im, 3),
        "brightness_delta": round(im - rm, 3),
        "ref_brightness_sd": round(rs, 3),
        "img_brightness_sd": round(ins, 3),
        "contrast_delta_sd": round(ins - rs, 3),
    }


result = {}
for z in ZOOMS:
    ref = load("two-layer", z)
    result[z] = {"two_layer": PERF["two-layer"][z]}
    for p in ["near-0.25", "near-0.40"]:
        s = stats(ref, load(p, z))
        s.update(PERF[p][z])
        result[z][p] = s

stats_path = os.path.join(OUT_DIR, "near-layer-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

w, h = load("two-layer", ZOOMS[0]).size
sheet = Image.new("RGB", (w * 3, (h + 24) * 4 + 24), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, z in enumerate(ZOOMS):
    y = 24 + i * (h + 24)
    for j, p in enumerate(PASSES):
        sheet.paste(load(p, z), (j * w, y))
        d.text((j * w + 6, y - 16), f"z{z} {p}", fill=(235, 235, 235))
sheet_path = os.path.join(OUT_DIR, "near-layer-comparison.png")
sheet.save(sheet_path)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("sheet:", sheet_path)
