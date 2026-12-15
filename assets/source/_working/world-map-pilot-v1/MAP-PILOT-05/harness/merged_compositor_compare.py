# -*- coding: utf-8 -*-
"""探针 Q：离线统计单 Shader 闭环 terrain-only vs near-0.15 / near-0.30。

one-hot mask 地形混合 + 近景残差加法在同一 Shader 内完成；对照两近景档相对地形基线的
亮度/对比/差异。仅记录 harness 实测；素材 CANDIDATE。
"""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = r"D:\kudi-godot\map-pilot05-merged-compositor-harness\shots"
OUT_DIR = os.path.join(ROOT, "validation", "godot", "merged-compositor")
os.makedirs(OUT_DIR, exist_ok=True)

ZOOMS = ["0.5000", "1.0000", "2.0000"]
PASSES = ["terrain-only", "near-0.15", "near-0.30"]
PERF = {
    "terrain-only": {"0.5000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 8.067},
                     "1.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.633},
                     "2.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.667}},
    "near-0.15": {"0.5000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.5},
                  "1.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.567},
                  "2.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.733}},
    "near-0.30": {"0.5000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.733},
                  "1.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.8},
                  "2.0000": {"draw_calls": 1, "texture_mem_bytes": 30113792, "avg_frame_ms": 6.633}},
}


def load(pass_label, z):
    return Image.open(os.path.join(SHOTS, f"q-{pass_label}-z{z}.png")).convert("RGB")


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
    ref = load("terrain-only", z)
    result[z] = {"terrain_only": PERF["terrain-only"][z]}
    for p in ["near-0.15", "near-0.30"]:
        s = stats(ref, load(p, z))
        s.update(PERF[p][z])
        result[z][p] = s

stats_path = os.path.join(OUT_DIR, "merged-compositor-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

w, h = load("terrain-only", ZOOMS[0]).size
sheet = Image.new("RGB", (w * 3, (h + 24) * 3 + 24), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, z in enumerate(ZOOMS):
    y = 24 + i * (h + 24)
    for j, p in enumerate(PASSES):
        sheet.paste(load(p, z), (j * w, y))
        d.text((j * w + 6, y - 16), f"z{z} {p}", fill=(235, 235, 235))
sheet_path = os.path.join(OUT_DIR, "merged-compositor-comparison.png")
sheet.save(sheet_path)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("sheet:", sheet_path)
