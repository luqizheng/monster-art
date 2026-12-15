# -*- coding: utf-8 -*-
"""探针 P：离线统计 source_color sampler 提示 × HDR 2D 四组合 vs 原始 sRGB PNG 裁剪。

对照口径：探针 K 同一张细节层顶部裁剪 1024×576。仅记录采样端色彩转换实测；
不做色彩定版，素材 CANDIDATE。
"""
import hashlib
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = r"D:\kudi-godot\map-pilot05-source-color-harness\shots"
DETAIL = r"D:\kudi-project\monster-art\assets\source\_working\world-map-pilot-v1\豆包大神\R2\grassland-detail-bandpass-2048-sat078.png"
OUT_DIR = os.path.join(ROOT, "validation", "godot", "source-color")
os.makedirs(OUT_DIR, exist_ok=True)

MODES = ["plain-off", "srgb-off", "plain-on", "srgb-on"]

ref = Image.open(DETAIL).convert("RGB").crop((0, 0, 1024, 576))
ref_px = ref.load()


def _stats(ref_px, px, w, h):
    mae = 0.0
    maxd = 0
    rv, iv = [], []
    for y in range(h):
        for x in range(w):
            a, b = ref_px[x, y], px[x, y]
            for k in range(3):
                maxd = max(maxd, abs(a[k] - b[k]))
                mae += abs(a[k] - b[k])
            rv.append(sum(a) / 3.0)
            iv.append(sum(b) / 3.0)
    n = len(rv)
    rm, im = sum(rv) / n, sum(iv) / n
    rs = (sum((v - rm) ** 2 for v in rv) / n) ** 0.5
    ins = (sum((v - im) ** 2 for v in iv) / n) ** 0.5
    return {
        "mae_per_channel": round(mae / (n * 3), 4),
        "max_channel_diff": maxd,
        "ref_brightness_mean": round(rm, 3),
        "shot_brightness_mean": round(im, 3),
        "brightness_delta": round(im - rm, 3),
        "ref_brightness_sd": round(rs, 3),
        "shot_brightness_sd": round(ins, 3),
    }


result = {}
for mode in MODES:
    shot = Image.open(os.path.join(SHOTS, f"p-color-{mode}.png")).convert("RGB")
    if shot.size != ref.size:
        shot = shot.resize(ref.size)
    result[mode] = _stats(ref_px, shot.load(), ref.size[0], ref.size[1])

# 配对：srgb vs plain（同 HDR 档），看 source_color 提示自身带来的差
for hdr in ["off", "on"]:
    a = Image.open(os.path.join(SHOTS, f"p-color-plain-{hdr}.png")).convert("RGB")
    b = Image.open(os.path.join(SHOTS, f"p-color-srgb-{hdr}.png")).convert("RGB")
    w, h = a.size
    ap, bp = a.load(), b.load()
    mae = 0.0
    maxd = 0
    for y in range(h):
        for x in range(w):
            for k in range(3):
                mae += abs(ap[x, y][k] - bp[x, y][k])
                maxd = max(maxd, abs(ap[x, y][k] - bp[x, y][k]))
    result[f"srgb_vs_plain_{hdr}"] = {
        "mae_per_channel": round(mae / (w * h * 3), 4),
        "max_channel_diff": maxd,
    }

with open(DETAIL, "rb") as f:
    result["detail_source"] = os.path.relpath(DETAIL, ROOT).replace("\\", "/")
    result["detail_sha256"] = hashlib.sha256(f.read()).hexdigest()
result["note"] = "probe P: source_color sampler hint x use_hdr_2d; no color grading decided; texture CANDIDATE"

stats_path = os.path.join(OUT_DIR, "source-color-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

labels = ["reference sRGB PNG"] + MODES
imgs = [ref] + [Image.open(os.path.join(SHOTS, f"p-color-{m}.png")).convert("RGB") for m in MODES]
row_h = ref.size[1] + 24
sheet = Image.new("RGB", (ref.size[0], row_h * len(imgs) + 24), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, (label, img) in enumerate(zip(labels, imgs)):
    y = 24 + i * row_h
    sheet.paste(img, (0, y))
    d.text((6, y - 18), label, fill=(235, 235, 235))
sheet_path = os.path.join(OUT_DIR, "source-color-comparison.png")
sheet.save(sheet_path)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("sheet:", sheet_path)
