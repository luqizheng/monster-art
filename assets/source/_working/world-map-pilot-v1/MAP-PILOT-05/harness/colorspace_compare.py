# -*- coding: utf-8 -*-
"""探针 K：离线统计引擎四口径截图 vs 原始 sRGB PNG 裁剪。

仅做像素口径对照；不做色彩定版。素材为 CANDIDATE，未通过真人双审核。
"""
import hashlib
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS_DIR = r"D:\kudi-godot\map-pilot05-colorspace-harness\shots"
DETAIL = r"D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\豆包大神\R2\grassland-detail-bandpass-2048-sat078.png"
OUT_DIR = os.path.join(ROOT, "validation", "godot", "r2m-colorspace")
os.makedirs(OUT_DIR, exist_ok=True)

MODES = ["raw", "gamma-roundtrip", "srgb-roundtrip", "linear-only"]

ref = Image.open(DETAIL).convert("RGB").crop((0, 0, 1024, 576))
ref_px = ref.load()


def stats_for(name: str) -> dict:
    shot = Image.open(os.path.join(SHOTS_DIR, f"k-color-{name}.png")).convert("RGB")
    if shot.size != ref.size:
        shot = shot.resize(ref.size)
    px = shot.load()
    mae = 0.0
    maxd = 0
    ref_vals = []
    shot_vals = []
    for y in range(ref.size[1]):
        for x in range(ref.size[0]):
            r0, g0, b0 = ref_px[x, y]
            r1, g1, b1 = px[x, y]
            d = abs(r0 - r1) + abs(g0 - g1) + abs(b0 - b1)
            mae += d / 3.0
            maxd = max(maxd, abs(r0 - r1), abs(g0 - g1), abs(b0 - b1))
            ref_vals.append((r0 + g0 + b0) / 3.0)
            shot_vals.append((r1 + g1 + b1) / 3.0)
    n = len(ref_vals)
    ref_mean = sum(ref_vals) / n
    shot_mean = sum(shot_vals) / n
    ref_sd = (sum((v - ref_mean) ** 2 for v in ref_vals) / n) ** 0.5
    shot_sd = (sum((v - shot_mean) ** 2 for v in shot_vals) / n) ** 0.5
    return {
        "mae_per_channel": round(mae / n, 4),
        "max_channel_diff": maxd,
        "ref_brightness_mean": round(ref_mean, 3),
        "shot_brightness_mean": round(shot_mean, 3),
        "brightness_delta": round(shot_mean - ref_mean, 3),
        "ref_brightness_sd": round(ref_sd, 3),
        "shot_brightness_sd": round(shot_sd, 3),
    }


result = {mode: stats_for(mode) for mode in MODES}

with open(DETAIL, "rb") as f:
    detail_sha = hashlib.sha256(f.read()).hexdigest()
result["detail_source"] = os.path.relpath(DETAIL, ROOT).replace("\\", "/")
result["detail_sha256"] = detail_sha
result["note"] = "probe K color-space pipeline comparison; no color grading decided; texture CANDIDATE"

stats_path = os.path.join(OUT_DIR, "colorspace-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

# 并排对照图：reference + 四档，2 列 3 行
labels = ["reference sRGB PNG"] + MODES
imgs = [ref] + [Image.open(os.path.join(SHOTS_DIR, f"k-color-{m}.png")).convert("RGB") for m in MODES]
positions = [(0, 24), (1024, 24), (0, 576 + 24), (1024, 576 + 24), (0, 576 * 2 + 24)]
sheet = Image.new("RGB", (ref.size[0] * 2, ref.size[1] * 3 + 72), (24, 24, 24))
from PIL import ImageDraw

d = ImageDraw.Draw(sheet)
for label, img, (x, y) in zip(labels, imgs, positions):
    sheet.paste(img, (x, y))
    d.text((x + 6, y - 18), label, fill=(235, 235, 235))
sheet_path = os.path.join(OUT_DIR, "colorspace-comparison.png")
sheet.save(sheet_path)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("sheet:", sheet_path)
