# -*- coding: utf-8 -*-
"""p2z11 31° 房屋立面/落地锚点探针归档（CANDIDATE / PROPOSED）。

p2z11 复用 p2z10 的沿街 OBB 布局、地形、道路、水、农田、植被和阴影层，只替换
房屋程序化绘制器：
- 地面布局/碰撞仍按 2D 正俯视 OBB；
- 房屋体量按偏离垂直约 31° 的近正交分层投影；
- 绘制可见南/侧立面、山墙、门窗、石基、檐口和地面接触影；
- 根节点不再整体旋转，yaw 传入投影函数，避免“南墙”随房屋局部朝向转错。

渲染工程：D:\\kudi-godot\\map-pilot05-p2z11-m8-harness。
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
SRC = Path(r"D:\kudi-godot\map-pilot05-p2z11-m8-harness")
NEW = SRC / "shots"
OLD = ROOT / "validation" / "godot" / "p2z10-m8"
OUT = ROOT / "validation" / "godot" / "p2z11-m8"
SNAP = ROOT / "harness" / "godot-harness-p2z11-m8"
LAYOUT = ROOT / "M8-FOREST" / "validation" / "village-layout-p2z10.json"
OUT.mkdir(parents=True, exist_ok=True)
SNAP.mkdir(parents=True, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for key in KEYS:
    shutil.copy2(NEW / f"m8-p2z11-{key}.png", OUT / f"m8-p2z11-{key}.png")

run_log_src = NEW / "p2z11-run.log"
if run_log_src.exists():
    shutil.copy2(run_log_src, OUT / "p2z11-run.log")


def vertical_sheet(keys: list[str], labels: list[str], out_name: str, title: str) -> None:
    w, h = 1024, 576
    sheet = Image.new("RGB", (w + 16, 28 + len(keys) * (h + 24) + 8), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (key, label) in enumerate(zip(keys, labels)):
        y = 28 + i * (h + 24)
        draw.text((10, y), label, fill=(220, 220, 220), font=FONT)
        sheet.paste(Image.open(OUT / f"m8-p2z11-{key}.png").convert("RGB"), (8, y + 14))
    sheet.save(OUT / out_name)


vertical_sheet(
    ["map-fit", "out-2x"],
    ["map-fit zoom 0.25", "out-2x zoom 0.50"],
    "m8-p2z11-overview-sheet.png",
    "p2z11 31-degree object presentation probe — overview",
)
vertical_sheet(
    ["village", "village-wide", "field-upper"],
    ["max zoom-in: roofs + visible facades", "mid zoom: south + northeast arcs", "fields unchanged"],
    "m8-p2z11-maxzoom-sheet.png",
    "p2z11 31-degree object presentation probe — zoom sheet",
)

# ---- p2z10 / p2z11 同视角对照 ----
COMPARE_BOXES = [
    ("south-frontage", "village", (175, 295, 735, 465), 1.18),
    ("northeast-frontage", "village", (625, 135, 840, 275), 1.55),
]
panels = []
for tag, view, box, scale in COMPARE_BOXES:
    a = Image.open(OLD / f"m8-p2z10-{view}.png").convert("RGB").crop(box)
    b = Image.open(OUT / f"m8-p2z11-{view}.png").convert("RGB").crop(box)
    size = (int(a.width * scale), int(a.height * scale))
    a = a.resize(size, Image.Resampling.LANCZOS)
    b = b.resize(size, Image.Resampling.LANCZOS)
    row = Image.new("RGB", (a.width, a.height * 2 + 34), (18, 18, 18))
    draw = ImageDraw.Draw(row)
    draw.text((8, 8), f"{tag} / p2z10 top-down roof symbols", fill=(235, 235, 235), font=FONT_SMALL)
    draw.text((8, a.height + 26), f"{tag} / p2z11 31-degree roof + facade probe", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 24))
    row.paste(b, (0, a.height + 50))
    panels.append(row)

width = sum(im.width for im in panels) + 20 * (len(panels) - 1)
height = max(im.height for im in panels) + 44
compare = Image.new("RGB", (width, height), (18, 18, 18))
draw = ImageDraw.Draw(compare)
draw.text(
    (8, 8),
    "p2z10 vs p2z11 — same layout JSON; only house projection/facade/contact rendering changed",
    fill=(240, 240, 240),
    font=FONT,
)
x = 0
for im in panels:
    compare.paste(im, (x, 36))
    x += im.width + 20
compare.save(OUT / "p2z11-vs-p2z10-facade-compare.png")

# ---- 最大缩放局部 nearest-neighbor 放大 ----
ZOOM_BOXES = [
    ("south-row", "village", (185, 305, 715, 455)),
    ("northeast-row", "village", (630, 150, 825, 265)),
]
zoom_rows = []
z = 3
for tag, view, box in ZOOM_BOXES:
    a = Image.open(OLD / f"m8-p2z10-{view}.png").convert("RGB").crop(box)
    b = Image.open(OUT / f"m8-p2z11-{view}.png").convert("RGB").crop(box)
    a = a.resize((a.width * z, a.height * z), Image.Resampling.NEAREST)
    b = b.resize((b.width * z, b.height * z), Image.Resampling.NEAREST)
    row = Image.new("RGB", (a.width + b.width + 24, a.height + 34), (18, 18, 18))
    rd = ImageDraw.Draw(row)
    rd.text((8, 8), f"{tag} / p2z10", fill=(235, 235, 235), font=FONT_SMALL)
    rd.text((a.width + 20, 8), f"{tag} / p2z11", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 30))
    row.paste(b, (a.width + 24, 30))
    zoom_rows.append(row)
zw = max(im.width for im in zoom_rows)
zh = sum(im.height + 12 for im in zoom_rows) + 34
zoom_sheet = Image.new("RGB", (zw, zh), (18, 18, 18))
zd = ImageDraw.Draw(zoom_sheet)
zd.text((8, 8), "p2z11 facade/contact detail — nearest-neighbor 3x crops", fill=(240, 240, 240), font=FONT)
y = 30
for im in zoom_rows:
    zoom_sheet.paste(im, (0, y))
    y += im.height + 12
zoom_sheet.save(OUT / "p2z11-facade-detail-zoom.png")


def arr(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0


def luma(image: np.ndarray) -> np.ndarray:
    return image[..., 0] * 0.299 + image[..., 1] * 0.587 + image[..., 2] * 0.114


luma_check: dict[str, dict[str, float | int]] = {}
for key in KEYS:
    a = arr(OLD / f"m8-p2z10-{key}.png")
    b = arr(OUT / f"m8-p2z11-{key}.png")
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

run_log = run_log_src.read_text(encoding="utf-8", errors="replace") if run_log_src.exists() else ""
draw_calls: dict[str, int] = {}
frame_ms: dict[str, float] = {}
for m in re.finditer(
    r"\[shot\] m8-p2z11-([a-z0-9-]+)\.png.*?draw_calls=(\d+).*?avg=([0-9.]+)ms",
    run_log,
    flags=re.S,
):
    draw_calls[m.group(1)] = int(m.group(2))
    frame_ms[m.group(1)] = float(m.group(3))

stats = {
    "schema": "p2z11-m8-godot-stats-v1",
    "status": "CANDIDATE / PROPOSED",
    "visual_decision_basis": "AGENTS.md §3.1 and VIS-019: terrain/simulation footprint stays top-down; "
                             "buildings/trees use an approximately 31-degree off-vertical 3/4 bird's-eye "
                             "near-orthographic presentation with roof, visible facade, ground contact and shadow.",
    "ai_visual_review": "CONDITIONAL PASS as a minimal procedural projection/facade/anchor probe. "
                        "At zoom 1 the 12 houses now read as small volumes with roof planes, south/side walls, "
                        "doors/windows, stone bases and ground contact shadows while retaining the p2z10 road "
                        "relationships and OBB footprints. It is NOT a final art pass: proportions, roof pitch, "
                        "window/door detail, gable handling and material softness remain procedural and may look "
                        "stiff/noisy; zoomed-out houses are still simple symbols. Not human art approval, reusable "
                        "building art, Release content, or main-game integration.",
    "scope": "p2z11 building presentation probe. p2z10 layout JSON, terrain, road/ruts/bridge, fields, water, "
             "vegetation nodes, tree sprites and simulation footprints are unchanged; only the house painter and "
             "house node yaw handling changed.",
    "projection": {
        "tilt_from_vertical_deg": 31.0,
        "equivalent_elevation_from_horizontal_deg": 59.0,
        "ground_y_scale": round(float(np.cos(np.deg2rad(31.0))), 5),
        "vertical_z_scale": round(float(np.sin(np.deg2rad(31.0))), 5),
        "wall_height_local_px": 12.5,
        "roof_height_local_px": 10.5,
        "screen_north": "negative Y",
        "camera_side": "south / bottom of screen",
        "footprint_note": "Layout, mask, collision and selection remain p2z10 top-down OBB data; projection is presentation-only.",
    },
    "godot": "4.7.2-stable (official) mono win64",
    "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
    "viewport": "1024x576",
    "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
    "harness": str(SRC),
    "harness_snapshot": "harness/godot-harness-p2z11-m8/",
    "layout_source": "M8-FOREST/validation/village-layout-p2z10.json",
    "layout_generator": "harness/m8_village_layout_p2z10.py",
    "layout_seed": layout.get("seed"),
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
        "width_range": [round(min(float(h["width"]) for h in houses), 1), round(max(float(h["width"]) for h in houses), 1)],
        "depth_range": [round(min(float(h["depth"]) for h in houses), 1), round(max(float(h["depth"]) for h in houses), 1)],
    },
    "luma_check_vs_p2z10": luma_check,
    "known_visual_limitations": [
        "Procedural geometry is a presentation probe, not a final house sprite/model or approved architectural style.",
        "Doors/windows/timber lines can become noisy at zoom 0.5 and below; LOD suppression is not implemented.",
        "Roof pitch, eave thickness, gable triangles, chimney/annex/fence/yard details and facade material variation need human art direction.",
        "The visible facade is selected from the projected south-facing OBB edge; mixed ridge orientations and intersections need further review.",
        "Vertical screen offset changes visual silhouette but does not change p2z10 collision, z-order model, road connection sampling or simulation footprint.",
        "p2z10 layout sparsity/regularity, missing yards/paths/public buildings, bridge equal-width issue and road-centerline limitations remain OPEN.",
        "All outputs are candidate harness validation, not human art/technical release approval or Godot main-project VALIDATION.",
    ],
}
(OUT / "p2z11-m8-godot-stats.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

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
