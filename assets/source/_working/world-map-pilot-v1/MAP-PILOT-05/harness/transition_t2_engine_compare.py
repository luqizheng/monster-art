"""探针 F（引擎内 FP mask 混合）与探针 E（离线 CPU）对照统计与总览图。

边界扰动形态不同：E 为确定性随机游走，F 为两层正弦近似；两侧条带应基本一致，
差异主要落在过渡带。本脚本只做观感/数值对照，不构成素材验收。
"""
import os
import json
import hashlib

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"D:\kudi-project\monster-art"
OFF_REL = r"assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/validation/transition"
ENG_DIR = r"D:\kudi-godot\map-pilot05-t2-transition-harness/shots"
BANDS = [32, 64, 128]

off_dir = os.path.join(ROOT, OFF_REL)
records = {"engine_backend": "Forward Plus / Vulkan 1.3", "note": "boundary perturb differs: E random-walk vs F sin layers; compare side strips, not boundary parity", "bands": []}
panels = []

for b in BANDS:
    off_img = Image.open(os.path.join(off_dir, f"t2-band{b:03d}.png")).convert("RGB")
    eng_path = os.path.join(ENG_DIR, f"t2-f-band{b}-z1.0000.png")
    eng_img = Image.open(eng_path).convert("RGB")
    a = np.asarray(off_img).astype(np.int16)
    c = np.asarray(eng_img).astype(np.int16)
    diff = np.abs(a - c)
    h, w = a.shape[:2]
    # 左右各 128px 条带（避开过渡带）
    left = diff[:, :128]
    right = diff[:, w - 128:]
    lum_e = 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]
    rec = {
        "band_px": b,
        "overall_mae": round(float(diff.mean()), 3),
        "overall_max": int(diff.max()),
        "left_strip_mae": round(float(left.mean()), 3),
        "right_strip_mae": round(float(right.mean()), 3),
        "engine_lum_mean": round(float(lum_e.mean()), 2),
        "engine_lum_sd": round(float(lum_e.std()), 2),
        "engine_file": eng_path.replace("\\", "/"),
    }
    records["bands"].append(rec)
    print(f"band {b:3d}px: MAE {rec['overall_mae']} / max {rec['overall_max']}  L {rec['left_strip_mae']}  R {rec['right_strip_mae']}  eng lum {rec['engine_lum_mean']}/{rec['engine_lum_sd']}")

    panels.append((f"E offline band {b}px", off_img.resize((320, 320), Image.BILINEAR)))
    panels.append((f"F engine band {b}px", eng_img.resize((320, 320), Image.BILINEAR)))

sheet = Image.new("RGB", (640, 3 * 344), (24, 24, 24))
draw = ImageDraw.Draw(sheet)
for i, (label, panel) in enumerate(panels):
    row = i // 2
    col = i % 2
    sheet.paste(panel, (col * 320, row * 344 + 24))
    draw.text((col * 320 + 8, row * 344 + 6), label, fill=(235, 235, 235))
sheet_path = os.path.join(off_dir, "t2-engine-offline-comparison.png")
sheet.save(sheet_path)
records["sheet"] = os.path.join(OFF_REL, "t2-engine-offline-comparison.png").replace("\\", "/")

with open(os.path.join(off_dir, "t2-engine-compare-stats.json"), "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
print("sheet:", sheet_path)
