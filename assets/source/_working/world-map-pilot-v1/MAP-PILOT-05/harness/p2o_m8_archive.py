# -*- coding: utf-8 -*-
"""L3 分布层避让探针（p2o）：精灵避让水路/路网/农田/聚落环；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

本轮只验证避让规则在引擎内的观感：被移除节点本轮不补发，数量下降为预期；
避让口径（路肩退避半径、田内是否允许孤树、聚落庭院树）均为 PROPOSED 临时值，待真人美术定版。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2o-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2o-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2o-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2o-{k}.png"), os.path.join(OUT, f"m8-p2o-{k}.png"))


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2o-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2o-overview-sheet.png",
      "L3 avoidance p2o — overview")
stack([os.path.join(OUT, f"m8-p2o-{k}.png") for k in ["village", "village-wide", "field-upper"]],
      ["max zoom-in: village (trees cleared from ring)", "zoom 0.5: village cluster", "max zoom-in: fields (no trees inside plots)"],
      "m8-p2o-maxzoom-sheet.png", "L3 avoidance p2o — max zoom-in")

stats = {"schema": "p2o-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L3 distribution-layer avoidance probe: remove forest/sprite nodes that fall on water, fields, roads/road shoulders or inside the settlement ring; verify clean separation in-engine. Removed nodes are NOT re-densely repopulated this round.",
         "proposal": "Deterministic post-pass over the deployed p2n layout (seed 20261222): forbid sprites where water/field coverage > 0.20; forbid road overlap using coverage > 0.20 plus a 14 world-px road-shoulder margin; forbid non-bush sprites inside the settlement ellipse; bushes kept in the village as reserved courtyard greenery. Avoidance radii and in-field lone trees are PROPOSED.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2o-m8-harness (copy of p2n-m8; forest-layout.json swapped for p2o-avoided layout)",
         "harness_snapshot": "harness/godot-harness-p2o-m8/",
         "avoidance_params": {"mask_threshold": 0.20, "road_edge_low": 0.05, "road_margin_world_px": 14.0,
                               "village_ellipse": {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0}},
         "layout_source": "M8-FOREST/validation/forest-layout-p2o.json (622 sprites; derived from p2n deployed 770)",
         "before": 770, "after": 622, "removed": 148,
         "removal_reasons": {"water": 31, "field": 65, "village": 31, "road": 50},
         "post_check": {"on_road": 0, "on_field": 0, "on_water": 0, "non_bush_in_village": 0, "bush_in_village": 2},
         "placed": 622, "placeholders": 14, "texture_mem_bytes": 106032128,
         "draw_calls": {"map-fit": 1273, "out-2x": 262, "village": 91, "village-wide": 343, "field-upper": 104},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.667, "village": 6.733, "village-wide": 6.733, "field-upper": 6.633},
         "open_items": "避让半径/作物内是否允许零星孤树/聚落庭院树口径待真人美术定版；可行域内是否补足被移节点数量、森林密度回升幅度由正式分区接模拟层后决定；本轮未改地形/材质，阴影参数仍挂起。"}
json.dump(stats, open(os.path.join(OUT, "p2o-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2o-m8-harness", fn), os.path.join(SNAP, fn))
# 避让后布局随快照归档，便于复现。
shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2o-m8-harness", "forest-layout.json"),
             os.path.join(SNAP, "forest-layout.json"))

print("archived", sorted(os.listdir(OUT)))
