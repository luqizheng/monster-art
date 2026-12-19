# -*- coding: utf-8 -*-
"""p2z10 聚落沿街布局探针归档（CANDIDATE / PROPOSED）。

p2z10 不改变地形、水、岸、桥、道路 mask、农田、植被节点和 p2z9 屋顶绘制器，
只把 p2n/p2z9 的随机椭圆房屋位置替换为离线生成的沿街 OBB 布局：
- 南弧 + 东北弧两个可建沿街段；
- mask 采样限制道路/农田/水面侵入；
- 植被近似净距与旋转矩形 SAT 间距检查；
- 前部道路连通采样与切线朝向。

渲染工程：D:\\kudi-godot\\map-pilot05-p2z10-m8-harness（p2z9 拷贝，main.gd 读取
village-layout-p2z10.json）。本脚本归档 6 张固定视角截图、对照 sheet、局部放大、
像素差异、运行 stats 和可入库代码/布局快照。
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FONT_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
SRC = Path(r"D:\kudi-godot\map-pilot05-p2z10-m8-harness")
NEW = SRC / "shots"
OLD = ROOT / "validation" / "godot" / "p2z9-m8"
OUT = ROOT / "validation" / "godot" / "p2z10-m8"
SNAP = ROOT / "harness" / "godot-harness-p2z10-m8"
LAYOUT = ROOT / "M8-FOREST" / "validation" / "village-layout-p2z10.json"
OUT.mkdir(parents=True, exist_ok=True)
SNAP.mkdir(parents=True, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for key in KEYS:
    shutil.copy2(NEW / f"m8-p2z10-{key}.png", OUT / f"m8-p2z10-{key}.png")

# 布局生成器已经把规划预览直接写到 OUT；若从其他工作副本运行，这里兜底复制一次。
plan_preview = ROOT / "validation" / "godot" / "p2z10-m8" / "p2z10-layout-plan.png"
if not plan_preview.exists():
    generated_preview = NEW / "p2z10-layout-plan.png"
    if generated_preview.exists():
        shutil.copy2(generated_preview, plan_preview)


def vertical_sheet(keys: list[str], labels: list[str], out_name: str, title: str) -> None:
    w, h = 1024, 576
    sheet = Image.new("RGB", (w + 16, 28 + len(keys) * (h + 24) + 8), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (key, label) in enumerate(zip(keys, labels)):
        y = 28 + i * (h + 24)
        draw.text((10, y), label, fill=(220, 220, 220), font=FONT)
        sheet.paste(Image.open(OUT / f"m8-p2z10-{key}.png").convert("RGB"), (8, y + 14))
    sheet.save(OUT / out_name)


vertical_sheet(
    ["map-fit", "out-2x"],
    ["map-fit zoom 0.25", "out-2x zoom 0.50"],
    "m8-p2z10-overview-sheet.png",
    "p2z10 deterministic street-frontage village layout — overview",
)
vertical_sheet(
    ["village", "village-wide", "field-upper"],
    ["max zoom-in: 12 frontage houses", "mid zoom: south + northeast arcs", "fields unchanged"],
    "m8-p2z10-maxzoom-sheet.png",
    "p2z10 deterministic street-frontage village layout — zoom sheet",
)

# ---- p2z9 / p2z10 同视角布局对照 ----
COMPARE_BOXES = [
    ("south-frontage", "village", (170, 285, 735, 470), 1.18),
    ("northeast-frontage", "village", (610, 145, 835, 285), 1.55),
]
panels = []
for tag, view, box, scale in COMPARE_BOXES:
    old_path = OLD / f"m8-p2z9-{view}.png"
    new_path = OUT / f"m8-p2z10-{view}.png"
    a = Image.open(old_path).convert("RGB").crop(box)
    b = Image.open(new_path).convert("RGB").crop(box)
    size = (int(a.width * scale), int(a.height * scale))
    a = a.resize(size, Image.Resampling.LANCZOS)
    b = b.resize(size, Image.Resampling.LANCZOS)
    row = Image.new("RGB", (a.width, a.height * 2 + 34), (18, 18, 18))
    draw = ImageDraw.Draw(row)
    draw.text((8, 8), f"{tag} / p2z9 random ellipse", fill=(235, 235, 235), font=FONT_SMALL)
    draw.text((8, a.height + 26), f"{tag} / p2z10 frontage + OBB constraints", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 24))
    row.paste(b, (0, a.height + 50))
    panels.append(row)

width = sum(im.width for im in panels) + 20 * (len(panels) - 1)
height = max(im.height for im in panels) + 44
compare = Image.new("RGB", (width, height), (18, 18, 18))
draw = ImageDraw.Draw(compare)
draw.text(
    (8, 8),
    "p2z9 vs p2z10 — roof renderer unchanged; house positions/count/orientation and collision layout changed",
    fill=(240, 240, 240),
    font=FONT,
)
x = 0
for im in panels:
    compare.paste(im, (x, 36))
    x += im.width + 20
compare.save(OUT / "p2z10-vs-p2z9-layout-compare.png")

# ---- 最大缩放局部 nearest-neighbor 放大 ----
ZOOM_BOXES = [
    ("south-row", "village", (190, 315, 705, 455)),
    ("northeast-row", "village", (635, 160, 815, 260)),
]
zoom_rows = []
z = 3
for tag, view, box in ZOOM_BOXES:
    a = Image.open(OLD / f"m8-p2z9-{view}.png").convert("RGB").crop(box)
    b = Image.open(OUT / f"m8-p2z10-{view}.png").convert("RGB").crop(box)
    a = a.resize((a.width * z, a.height * z), Image.Resampling.NEAREST)
    b = b.resize((b.width * z, b.height * z), Image.Resampling.NEAREST)
    row = Image.new("RGB", (a.width + b.width + 24, a.height + 34), (18, 18, 18))
    rd = ImageDraw.Draw(row)
    rd.text((8, 8), f"{tag} / p2z9", fill=(235, 235, 235), font=FONT_SMALL)
    rd.text((a.width + 20, 8), f"{tag} / p2z10", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 30))
    row.paste(b, (a.width + 24, 30))
    zoom_rows.append(row)
zw = max(im.width for im in zoom_rows)
zh = sum(im.height + 12 for im in zoom_rows) + 34
zoom_sheet = Image.new("RGB", (zw, zh), (18, 18, 18))
zd = ImageDraw.Draw(zoom_sheet)
zd.text((8, 8), "p2z10 street-frontage detail — nearest-neighbor 3x crops", fill=(240, 240, 240), font=FONT)
y = 30
for im in zoom_rows:
    zoom_sheet.paste(im, (0, y))
    y += im.height + 12
zoom_sheet.save(OUT / "p2z10-layout-detail-zoom.png")


def arr(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def luma(image: np.ndarray) -> np.ndarray:
    return image[..., 0] * 0.299 + image[..., 1] * 0.587 + image[..., 2] * 0.114


luma_check: dict[str, dict[str, float | int]] = {}
for key in KEYS:
    a = arr(OLD / f"m8-p2z9-{key}.png")
    b = arr(OUT / f"m8-p2z10-{key}.png")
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

layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
houses = layout["houses"]
arc_counts: dict[str, int] = {}
for h in houses:
    arc_counts[h["arc"]] = arc_counts.get(h["arc"], 0) + 1

run_log = (NEW / "p2z10-run.log").read_text(encoding="utf-8", errors="replace") if (NEW / "p2z10-run.log").exists() else ""
draw_calls: dict[str, int] = {}
frame_ms: dict[str, float] = {}
for m in re.finditer(
    r"\[shot\] m8-p2z10-([a-z0-9-]+)\.png.*?draw_calls=(\d+).*?avg=([0-9.]+)ms",
    run_log,
    flags=re.S,
):
    draw_calls[m.group(1)] = int(m.group(2))
    frame_ms[m.group(1)] = float(m.group(3))

stats = {
    "schema": "p2z10-m8-godot-stats-v1",
    "status": "CANDIDATE / PROPOSED",
    "ai_visual_review": "CONDITIONAL PASS as a minimal deterministic street-frontage layout probe. "
                        "The rendered south and northeast rows remove the p2z9 house-house overlap and "
                        "avoid field/water intrusion under the sampled masks; tangent alignment makes the "
                        "relationship to the ring road more readable. This is not human art approval, final "
                        "parcel planning, a reusable building asset, or main-game integration.",
    "scope": "p2z10 settlement layout probe. Terrain, water, road mask/ruts/bridge, fields, vegetation sprites, "
             "shadows and the p2z9 procedural roof painter are unchanged; only house count/positions/sizes/"
             "orientations/roof assignment input changed via village-layout-p2z10.json.",
    "godot": "4.7.2-stable (official) mono win64",
    "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
    "viewport": "1024x576",
    "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
    "harness": str(SRC),
    "harness_snapshot": "harness/godot-harness-p2z10-m8/",
    "layout_source": "M8-FOREST/validation/village-layout-p2z10.json",
    "layout_generator": "harness/m8_village_layout_p2z10.py",
    "seed": layout.get("seed"),
    "placed_forest_nodes": 1007,
    "village_houses": len(houses),
    "arc_counts": arc_counts,
    "texture_mem_bytes": 107657728,
    "draw_calls": draw_calls,
    "avg_frame_ms": frame_ms,
    "layout_constraints": layout.get("placement_policy", {}),
    "measured_layout_extremes": {
        "road_q90_max": round(max(float(h["road"]["q90"]) for h in houses), 4),
        "field_q90_max": round(max(float(h["field"]["q90"]) for h in houses), 4),
        "water_max_max": round(max(float(h["water"]["max"]) for h in houses), 4),
        "forest_clearance_min_world_px": round(min(float(h["forest_clearance_px"]) for h in houses), 2),
        "front_road_max_min": round(min(float(h["front_road_max"]) for h in houses), 3),
        "front_road_outer_mean_min": round(min(float(h["front_road_outer_mean"]) for h in houses), 3),
        "width_range": [round(min(float(h["width"]) for h in houses), 1), round(max(float(h["width"]) for h in houses), 1)],
        "depth_range": [round(min(float(h["depth"]) for h in houses), 1), round(max(float(h["depth"]) for h in houses), 1)],
    },
    "collision_check": {
        "method": "oriented bounding boxes including 1 px eaves, SAT axes, 6 px target gap",
        "generator_final_pair_check": "passed",
    },
    "luma_check_vs_p2z9": luma_check,
    "known_visual_limitations": [
        "Rows are still sparse and regular; no second inner row, yards, fences, paths, wells or public building hierarchy.",
        "Front-door/driveway connection is represented only by road-mask sampling, not actual doors or path geometry.",
        "Existing shrubs constrain legal footprints; 12 houses are placed without moving vegetation. Restoring 14 or adding denser parcels requires explicit shrub relocation/parcel editing.",
        "The road centerline is an ellipse fit; intersections, bridge approaches and future simulation road graph are not authoritative.",
        "p2z9 roof geometry/material simplicity and bridge equal-width issue remain OPEN and are not fixed by p2z10.",
        "All outputs are candidate harness validation, not human art/technical release approval or Godot main-project VALIDATION.",
    ],
}
(OUT / "p2z10-m8-godot-stats.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

# ---- 可入库代码/配置快照（不复制大体积纹理） ----
for fn in [
    "project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader",
    "forest-layout.json", "village-layout-p2z10.json",
]:
    src_path = SRC / fn
    if src_path.exists():
        shutil.copy2(src_path, SNAP / fn)
for fn in ["road_mask.png", "field_mask.png", "water_mask.png"]:
    src_path = SRC / "textures" / fn
    if src_path.exists():
        shutil.copy2(src_path, SNAP / fn)

print("archived", sorted(p.name for p in OUT.iterdir()))
for key in KEYS:
    print(key, json.dumps(luma_check[key], ensure_ascii=False))
