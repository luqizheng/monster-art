"""探针 I：压缩模式对照统计与总览图（离线 CPU 分析）。

基准：lossless（mode=0 无损导入）。对照 lossy（mode=1）、bptc（mode=2 s3tc_bptc）。
MAE/max 基于引擎视口截图；ctex 体积取自 .godot/imported 真实字节。
"""
import os
import json
import re

import numpy as np
from PIL import Image, ImageDraw

HARNESS = r"D:\kudi-godot\map-pilot05-r2m-compress-harness"
ROOT = r"D:\kudi-project\monster-art"
OUT_REL = r"assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/validation"
OUT = os.path.join(ROOT, OUT_REL)
SHOTS = os.path.join(HARNESS, "shots")
PASSES = ["lossless", "lossy", "bptc"]
ZOOMS = ["0.3125", "1.0000", "4.0000"]

records = {"passes": {}, "zooms": {}}


def read_shot(pass_name: str, zoom: str) -> np.ndarray:
    p = os.path.join(SHOTS, f"{pass_name}-z{zoom}.png")
    return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


# ctex 体积：解析各 pass 侧车 dest_files
ctex_bytes = {}
for p in PASSES:
    total = 0
    seen = set()
    side_dir = os.path.join(HARNESS, f"textures-{p}")
    for fn in os.listdir(side_dir):
        if not fn.endswith(".import"):
            continue
        text = open(os.path.join(side_dir, fn), encoding="utf-8").read()
        for m in re.findall(r"res://([^\"]+\.ctex)", text):
            if m in seen:
                continue
            seen.add(m)
            fp = os.path.join(HARNESS, ".godot", "imported", os.path.basename(m))
            if os.path.exists(fp):
                total += os.path.getsize(fp)
    ctex_bytes[p] = total
records["ctex_bytes"] = ctex_bytes

base = {z: read_shot("lossless", z) for z in ZOOMS}
for p in PASSES:
    records["passes"][p] = {}
    for z in ZOOMS:
        cur = read_shot(p, z)
        diff = np.abs(cur - base[z])
        lum = 0.299 * cur[..., 0] + 0.587 * cur[..., 1] + 0.114 * cur[..., 2]
        records["passes"][p][z] = {
            "mae": round(float(diff.mean()), 3),
            "max": int(diff.max()),
            "lum_mean": round(float(lum.mean()), 2),
            "lum_sd": round(float(lum.std()), 2),
        }
        print(f"{p:9s} z{z}: MAE {records['passes'][p][z]['mae']} / max {records['passes'][p][z]['max']}  lum {records['passes'][p][z]['lum_mean']}/{records['passes'][p][z]['lum_sd']}")

# 总览图：行=缩放，列=压缩档
panel_w, panel_h = 426, 240
sheet = Image.new("RGB", (panel_w * 3, (panel_h + 24) * 3), (24, 24, 24))
draw = ImageDraw.Draw(sheet)
for r, z in enumerate(ZOOMS):
    for c, p in enumerate(PASSES):
        img = Image.open(os.path.join(SHOTS, f"{p}-z{z}.png")).convert("RGB").resize((panel_w, panel_h), Image.BILINEAR)
        sheet.paste(img, (c * panel_w, r * (panel_h + 24) + 24))
        draw.text((c * panel_w + 8, r * (panel_h + 24) + 6), f"{p} z{z}", fill=(235, 235, 235))

sheet_path = os.path.join(OUT, "r2m-compress-comparison.png")
sheet.save(sheet_path)
records["sheet"] = os.path.join(OUT_REL, "r2m-compress-comparison.png").replace("\\", "/")

stats_path = os.path.join(OUT, "r2m-compress-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
print("sheet:", sheet_path)
