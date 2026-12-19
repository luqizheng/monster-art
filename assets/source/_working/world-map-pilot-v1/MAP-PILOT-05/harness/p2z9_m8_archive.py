# -*- coding: utf-8 -*-
"""p2z9 程序化正俯视屋顶探针归档（CANDIDATE / PROPOSED）。

p2z8 的 ComfyUI 单体房屋 prompt 未得到可用 footprint；p2z9 不改变聚落布局、
道路、水、岸、植被、农田和桥，只把 p2n 以来的梯形占位块替换为 harness 内
确定性绘制的双坡屋顶、檐口、屋脊、屋面分色与材质线。

渲染：D:\\kudi-godot\\map-pilot05-p2z9-m8-harness（p2z7 拷贝，ROOT/截图前缀 + main.gd 房屋绘制）。
归档：6 张截图、总览/近景 sheet、p2z7/p2z9 对照、局部放大、像素差异 stats、代码快照。
"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FONT_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
SRC = r"D:\kudi-godot\map-pilot05-p2z9-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z7-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z9-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z9-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z9-{k}.png"), os.path.join(OUT, f"m8-p2z9-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sheet = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (path, label) in enumerate(zip(files, labels)):
        y = 28 + i * (h + 24)
        draw.text((10, y), label, fill=(220, 220, 220), font=FONT)
        sheet.paste(Image.open(path).convert("RGB"), (8, y + 14))
    sheet.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z9-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z9-overview-sheet.png",
      "p2z9 procedural top-down roofs — overview")
stack([os.path.join(OUT, f"m8-p2z9-{k}.png") for k in ["village", "village-wide", "field-upper"]],
      ["max zoom-in: village roofs", "mid zoom: village ring", "max zoom-in: fields unchanged"],
      "m8-p2z9-maxzoom-sheet.png", "p2z9 procedural top-down roofs — zoom sheet")

# ---- p2z7 / p2z9 对照 ----
COMPARE_BOXES = [
    ("village-roofs", "village", (150, 105, 875, 470), 1.12),
    ("village-midzoom", "village-wide", (285, 170, 735, 405), 1.35),
]
panels = []
for tag, view, box, scale in COMPARE_BOXES:
    a = Image.open(os.path.join(OLD, f"m8-p2z7-{view}.png")).convert("RGB").crop(box)
    b = Image.open(os.path.join(OUT, f"m8-p2z9-{view}.png")).convert("RGB").crop(box)
    size = (int(a.width * scale), int(a.height * scale))
    a = a.resize(size, Image.LANCZOS)
    b = b.resize(size, Image.LANCZOS)
    row = Image.new("RGB", (a.width, a.height * 2 + 34), (18, 18, 18))
    draw = ImageDraw.Draw(row)
    draw.text((8, 8), f"{tag} / p2z7 trapezoid placeholders", fill=(235, 235, 235), font=FONT_SMALL)
    draw.text((8, a.height + 26), f"{tag} / p2z9 procedural gable roofs", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 24))
    row.paste(b, (0, a.height + 50))
    panels.append(row)

width = sum(im.width for im in panels) + 20 * (len(panels) - 1)
height = max(im.height for im in panels) + 44
compare = Image.new("RGB", (width, height), (18, 18, 18))
draw = ImageDraw.Draw(compare)
draw.text((8, 8), "p2z7 vs p2z9 — only village house rendering changed; layout/roads/water/vegetation unchanged",
          fill=(240, 240, 240), font=FONT)
x = 0
for im in panels:
    compare.paste(im, (x, 36))
    x += im.width + 20
compare.save(os.path.join(OUT, "p2z9-vs-p2z7-roof-compare.png"))

# ---- 最大缩放局部 nearest-neighbor 放大 ----
ZOOM_BOXES = [
    ("west-cluster", "village", (210, 175, 475, 395)),
    ("east-cluster", "village", (535, 185, 805, 395)),
]
zoom_rows = []
z = 3
for tag, view, box in ZOOM_BOXES:
    a = Image.open(os.path.join(OLD, f"m8-p2z7-{view}.png")).convert("RGB").crop(box)
    b = Image.open(os.path.join(OUT, f"m8-p2z9-{view}.png")).convert("RGB").crop(box)
    a = a.resize((a.width * z, a.height * z), Image.Resampling.NEAREST)
    b = b.resize((b.width * z, b.height * z), Image.Resampling.NEAREST)
    row = Image.new("RGB", (a.width + b.width + 24, a.height + 34), (18, 18, 18))
    rd = ImageDraw.Draw(row)
    rd.text((8, 8), f"{tag} / p2z7", fill=(235, 235, 235), font=FONT_SMALL)
    rd.text((a.width + 20, 8), f"{tag} / p2z9", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 30))
    row.paste(b, (a.width + 24, 30))
    zoom_rows.append(row)
zw = max(im.width for im in zoom_rows)
zh = sum(im.height + 12 for im in zoom_rows) + 34
zoom_sheet = Image.new("RGB", (zw, zh), (18, 18, 18))
zd = ImageDraw.Draw(zoom_sheet)
zd.text((8, 8), "p2z9 procedural roof detail — nearest-neighbor 3x crops", fill=(240, 240, 240), font=FONT)
y = 30
for im in zoom_rows:
    zoom_sheet.paste(im, (0, y))
    y += im.height + 12
zoom_sheet.save(os.path.join(OUT, "p2z9-roof-detail-zoom.png"))


def arr(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def luma(image):
    return image[..., 0] * 0.299 + image[..., 1] * 0.587 + image[..., 2] * 0.114


luma_check = {}
for key in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z7-{key}.png"))
    b = arr(os.path.join(OUT, f"m8-p2z9-{key}.png"))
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
    "schema": "p2z9-m8-godot-stats-v1",
    "status": "CANDIDATE",
    "ai_visual_review": "CONDITIONAL PASS as a procedural top-down roof massing/material-direction probe. "
                        "At zoom 1.0 the village reads as controlled gable roofs rather than perspective "
                        "trapezoids; at zoom 0.5 the red/gray/straw roof clusters remain readable. This is not "
                        "human art approval, a reusable building asset, or a final settlement layout.",
    "scope": "p2z9 village roof rendering probe. The p2n deterministic positions/count/sizes and all p2z7 "
             "terrain, water, road, rut, bridge, field, vegetation and 1007 placed nodes are unchanged.",
    "p2z8_relation": "ComfyUI SDXL house prompts 0.1.0/0.2.0 failed to produce clean top-down footprints; p2z9 "
                    "tests the P4-aligned procedural footprint/material route instead of registering those "
                    "images as building sprites.",
    "godot": "4.7.2-stable (official) mono win64",
    "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
    "viewport": "1024x576",
    "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
    "harness": "D:/kudi-godot/map-pilot05-p2z9-m8-harness (copy of p2z7-m8; ROOT/prefix + main.gd village roof drawing)",
    "harness_snapshot": "harness/godot-harness-p2z9-m8/",
    "placed": 1007,
    "village_houses": 14,
    "texture_mem_bytes": 107657728,
    "draw_calls": {"map-fit": 1885, "out-2x": 533, "village": 121, "village-wide": 597,
                   "field-upper": 99, "river-bank": 220},
    "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.500, "village": 6.567, "village-wide": 6.633,
                     "field-upper": 6.800, "river-bank": 6.733},
    "roof_parameters": {
        "layout_seed": 20261229,
        "village": {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0, "count": 14},
        "footprint_world_px": {"width": [30.0, 44.0], "depth": [26.0, 38.0]},
        "roof_kind_thresholds": {"tile_red": "roll < 0.58", "shingle_gray": "0.58 <= roll < 0.82",
                                 "thatch_straw": "roll >= 0.82"},
        "orientation": "rad>0.30: 62% ellipse tangent / 38% radial +-0.14 rad; inner houses +-0.32 rad",
        "eave_width_px": 1.0,
        "ridge_axis": "long footprint axis; upper/left slope lighter and lower/right slope darker for upper-left light",
        "course_spacing_px": {"tile_red": 3.5, "shingle_gray": 2.9, "thatch_straw": 3.9},
        "ridge_line": "1.5 px dark base + 0.8 px light cap",
        "contact_shadow": "three low-alpha expanded rect layers, offset down-right; max alpha 0.06",
        "color_variation": "per-house scalar U(0.94,1.06)",
        "final_chimney": "removed in visual cleanup; initial 3 px chimney read as noise at target scale",
        "palettes_srgb_hex": {
            "tile_red": {"light": "#9D5437", "dark": "#82402B", "ridge": "#B67551", "edge": "#5A382B"},
            "shingle_gray": {"light": "#776B5E", "dark": "#62594F", "ridge": "#928677", "edge": "#453F38"},
            "thatch_straw": {"light": "#AB9562", "dark": "#917B50", "ridge": "#BEAB74", "edge": "#5D4E33"},
        },
        "z_index": "int(py)+1520 unchanged",
    },
    "luma_check_vs_p2z7": luma_check,
    "open_items": [
        "House placement is still the old random ellipse and can overlap; p2z9 does not solve parcel, yard, "
        "street-frontage or collision layout.",
        "Orientation uses ellipse tangent/radial heuristics, not a real road centerline graph or building entrance solve.",
        "Roof courses are simple linework and not approved tile/shingle/thatch textures or a reusable roof atlas.",
        "No doors, windows, gable ends, chimneys, dormers, wings, fences, wells, gardens or courtyards are included.",
        "No L-shaped or larger landmark buildings; village public building hierarchy remains unresolved.",
        "At zoom 0.25 roof line detail can average into flat color; dedicated LOD simplification has not been designed.",
        "All parameters are PROPOSED and require human art review; Godot harness validation is not main-game VALIDATION.",
    ],
}
with open(os.path.join(OUT, "p2z9-m8-godot-stats.json"), "w", encoding="utf-8") as f:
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
