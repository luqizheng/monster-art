# -*- coding: utf-8 -*-
"""p2z7 陆地土路车辙/路面层次探针（CANDIDATE / PROPOSED）。

在 p2z6 桥与岸带不变的前提下，仅修改陆地道路 shader：
- 24/48 双尺度圆周采样 road_mask.r 求连续路向，避免宽路在固定小半径内各向同性。
- 沿法线扫描 R>0.22 的覆盖范围，估计截面中心与半宽。
- 左右两条低对比压实辙痕，位置随半宽归一化并带慢漂移；强度沿道路方向成段变化。
- 跨河水段按 wsub 淡出，桥面仍走 p2z6 独立木板分支。

渲染：D:\\kudi-godot\\map-pilot05-p2z7-m8-harness（p2z6 拷贝，ROOT/截图前缀 + stitch.gdshader 陆地道路段）。
归档：6 张截图、总览/近景 sheet、p2z6/p2z7 对照、局部放大、像素差异 stats、代码快照。
"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FONT_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
SRC = r"D:\kudi-godot\map-pilot05-p2z7-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z6-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z7-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z7-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z7-{k}.png"), os.path.join(OUT, f"m8-p2z7-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sheet = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (path, label) in enumerate(zip(files, labels)):
        y = 28 + i * (h + 24)
        draw.text((10, y), label, fill=(220, 220, 220), font=FONT)
        sheet.paste(Image.open(path).convert("RGB"), (8, y + 14))
    sheet.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z7-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z7-overview-sheet.png",
      "p2z7 land-road rut / compacted-surface probe — overview")
stack([os.path.join(OUT, f"m8-p2z7-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river road approaches", "max zoom-in: village ring road", "max zoom-in: fields"],
      "m8-p2z7-maxzoom-sheet.png", "p2z7 land-road rut probe — max zoom-in")

# ---- p2z6 / p2z7 对照 ----
COMPARE_BOXES = [
    ("river-main-road", "river-bank", (0, 110, 1024, 576), 1.25),
    ("village-ring-road", "village", (20, 215, 930, 545), 1.25),
]
panels = []
for tag, view, box, scale in COMPARE_BOXES:
    a = Image.open(os.path.join(OLD, f"m8-p2z6-{view}.png")).convert("RGB").crop(box)
    b = Image.open(os.path.join(OUT, f"m8-p2z7-{view}.png")).convert("RGB").crop(box)
    size = (int(a.width * scale), int(a.height * scale))
    a = a.resize(size, Image.LANCZOS)
    b = b.resize(size, Image.LANCZOS)
    row = Image.new("RGB", (a.width, a.height * 2 + 34), (18, 18, 18))
    draw = ImageDraw.Draw(row)
    draw.text((8, 8), f"{tag} / p2z6 baseline", fill=(235, 235, 235), font=FONT_SMALL)
    draw.text((8, a.height + 26), f"{tag} / p2z7 soft ruts", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 24))
    row.paste(b, (0, a.height + 50))
    panels.append(row)

width = max(im.width for im in panels) + 20 * (len(panels) - 1)
height = max(im.height for im in panels) + 44
compare = Image.new("RGB", (width, height), (18, 18, 18))
draw = ImageDraw.Draw(compare)
draw.text((8, 8), "p2z6 vs p2z7 — land road surface only; bridges/water/vegetation unchanged",
          fill=(240, 240, 240), font=FONT)
x = 0
for im in panels:
    compare.paste(im, (x, 36))
    x += im.width + 20
compare.save(os.path.join(OUT, "p2z7-vs-p2z6-road-rut-compare.png"))

# ---- 关键路段 nearest-neighbor 放大 ----
ZOOM_BOXES = [
    ("river-approach", "river-bank", (0, 250, 650, 576)),
    ("village-ring", "village", (45, 260, 760, 505)),
]
zoom_rows = []
z = 2
for tag, view, box in ZOOM_BOXES:
    a = Image.open(os.path.join(OLD, f"m8-p2z6-{view}.png")).convert("RGB").crop(box)
    b = Image.open(os.path.join(OUT, f"m8-p2z7-{view}.png")).convert("RGB").crop(box)
    a = a.resize((a.width * z, a.height * z), Image.Resampling.NEAREST)
    b = b.resize((b.width * z, b.height * z), Image.Resampling.NEAREST)
    row = Image.new("RGB", (a.width + b.width + 24, a.height + 34), (18, 18, 18))
    rd = ImageDraw.Draw(row)
    rd.text((8, 8), f"{tag} / p2z6", fill=(235, 235, 235), font=FONT_SMALL)
    rd.text((a.width + 20, 8), f"{tag} / p2z7", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 30))
    row.paste(b, (a.width + 24, 30))
    zoom_rows.append(row)
zw = max(im.width for im in zoom_rows)
zh = sum(im.height + 12 for im in zoom_rows) + 34
zoom_sheet = Image.new("RGB", (zw, zh), (18, 18, 18))
zd = ImageDraw.Draw(zoom_sheet)
zd.text((8, 8), "p2z7 soft rut detail — nearest-neighbor 2x crops", fill=(240, 240, 240), font=FONT)
y = 30
for im in zoom_rows:
    zoom_sheet.paste(im, (0, y))
    y += im.height + 12
zoom_sheet.save(os.path.join(OUT, "p2z7-road-rut-detail-zoom.png"))


def arr(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def luma(image):
    return image[..., 0] * 0.299 + image[..., 1] * 0.587 + image[..., 2] * 0.114


luma_check = {}
for key in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z6-{key}.png"))
    b = arr(os.path.join(OUT, f"m8-p2z7-{key}.png"))
    d = luma(b) - luma(a)
    ad = np.abs(d)
    luma_check[key] = {
        "diff_mean": round(float(d.mean()), 5),
        "abs_mean": round(float(ad.mean()), 5),
        "diff_max_brighter": round(float(d.max()), 3),
        "diff_max_darker": round(float(d.min()), 3),
        "px_absdiff_gt_0.02": int((ad > 0.02).sum()),
        "px_absdiff_gt_0.05": int((ad > 0.05).sum()),
        "px_absdiff_gt_0.10": int((ad > 0.10).sum()),
        "px_absdiff_gt_0.02_frac": round(float((ad > 0.02).mean()), 5),
    }

stats = {
    "schema": "p2z7-m8-godot-stats-v1",
    "status": "CANDIDATE",
    "ai_visual_review": "CONDITIONAL PASS as a low-contrast procedural rut probe: at zoom 1.0 the main road and "
                        "village ring read as compacted wheel tracks; at zoom 0.5 they remain subtle road variation. "
                        "This is not human art approval and does not make the road mask or shader final.",
    "scope": "p2z7 land-road rut/surface hierarchy probe. p2z6 bridge, water, bank, reeds, stones, fields, buildings "
             "and all 1007 placed nodes are unchanged.",
    "proposal": "Rut positions/width/color/breakup/fades are PROPOSED. The effect is generated from the existing "
                "road_mask R channel and local moment/normal scan; no dedicated rut decal, centerline graph, road UV, "
                "mud geometry, puddles, tracks at intersections, or vehicle simulation exists yet.",
    "godot": "4.7.2-stable (official) mono win64",
    "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
    "viewport": "1024x576",
    "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
    "harness": "D:/kudi-godot/map-pilot05-p2z7-m8-harness (copy of p2z6-m8; ROOT/prefix + land road shader only)",
    "harness_snapshot": "harness/godot-harness-p2z7-m8/",
    "placed": 1007,
    "texture_mem_bytes": 107657728,
    "draw_calls": {"map-fit": 1885, "out-2x": 530, "village": 121, "village-wide": 597,
                   "field-upper": 106, "river-bank": 220},
    "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.767, "village": 6.567, "village-wide": 6.767,
                     "field-upper": 6.567, "river-bank": 6.667},
    "shader_delta": {
        "activation": "ra > 0.35 and wsub < 0.35; shore_fade=1-smoothstep(0.05,0.30,wsub)",
        "direction": "12 samples at radii 24 and 48 world px, weights 0.65 and 1.0; second-moment theta; continuous "
                     "theta is used for curved land roads (15-degree quantization remains bridge-only).",
        "direction_fade": "smoothstep(0.16,0.34,anisotropy)",
        "width_scan": "normal samples from -64 to +64 world px in 4 px steps; coverage threshold R>0.22; "
                      "center=(min_s+max_s)/2; half_width=clamp(extent/2,6,42)",
        "rut_geometry": "left/right offsets half_width*(0.395/0.425) with slow wander; soft width "
                        "clamp(half_width*0.17,2.4,4.6); max(left,right)",
        "longitudinal_variation": "clamp(0.62+0.22*sin(along*0.045+1.7)+0.16*sin(along*0.013+4.2),0.32,1)",
        "color": "rut_col=road*vec3(0.78,0.745,0.665); road=mix(road,rut_col,rut*0.22)",
        "center_dust": "exp(-(lateral/max(half_width*0.16,1))^2), mix toward (0.720,0.632,0.392) at 0.045",
        "wide_road_fade": "1-smoothstep(40,52,half_width), intended to suppress ambiguous intersections/plazas",
        "bridge": "unchanged p2z6 wood plank/rail/post/abutment/water-shadow branch",
    },
    "luma_check_vs_p2z6": luma_check,
    "open_items": [
        "Intersections, sharp bends and very wide road/plaza areas can still produce unstable tangent or width; ruts fade rather than solve topology.",
        "No signed-distance centerline or road UV; normalized width is estimated per fragment from mask scans and may differ at junctions.",
        "Ruts are clean procedural color variation; real dirt roads may need broken edges, mud, gravel, puddles, hoof/foot traffic and wear by road class.",
        "Bridge equal-width geometry remains the separately recorded p2z6 OPEN and was intentionally not changed here.",
        "All values are PROPOSED and require human art review; AI-generated vegetation remains outside formal asset approval and legal review.",
    ],
}
with open(os.path.join(OUT, "p2z7-m8-godot-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader",
           "forest-layout.json", "road_mask.png"]:
    src_path = os.path.join(SRC, "textures", fn) if fn.endswith(".png") else os.path.join(SRC, fn)
    if not os.path.exists(src_path) and fn.endswith(".png"):
        src_path = os.path.join(SRC, "textures", fn)
    if os.path.exists(src_path):
        shutil.copy2(src_path, os.path.join(SNAP, fn))

meta_path = os.path.join(SRC, "textures", "shadow-crown-meta.json")
if os.path.exists(meta_path):
    meta = json.load(open(meta_path, encoding="utf-8"))
    shadow_files = ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json",
                    "shadow-overlap-atten.json", "water_detail.png", "water_detail-meta.json",
                    "water_detail_preview.png"]
    for sid in meta.keys():
        shadow_files.extend([f"shadow-crown-{sid}.png", meta[sid]["flip"]["file"]])
    for fn in shadow_files:
        src_path = os.path.join(SRC, "textures", fn)
        if os.path.exists(src_path):
            shutil.copy2(src_path, os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
for key in KEYS:
    print(key, json.dumps(luma_check[key], ensure_ascii=False))
