# -*- coding: utf-8 -*-
"""L5 聚落占位探针（p2n）：环路内程序化低模房屋块；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

本轮只验证聚落位置、间距、房屋与树/路/田的尺度关系；占位块不是可复用建筑资产，不进 manifest。
正式房屋由建筑模块套件另接；聚落位置/规模须接模拟层。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2n-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2n-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2n-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2n-{k}.png"), os.path.join(OUT, f"m8-p2n-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2n-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2n-overview-sheet.png",
      "L5 village placeholder — overview")
stack([os.path.join(OUT, f"m8-p2n-{k}.png") for k in ["village", "village-wide", "field-upper"]],
      ["max zoom-in: village cluster", "zoom 0.5: village cluster", "max zoom-in: fields (unchanged)"],
      "m8-p2n-maxzoom-sheet.png", "L5 village placeholder — max zoom-in")

stats = {"schema": "p2n-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L5 village placeholder probe: verify settlement position, spacing and house-to-tree/road/field scale in-engine; placeholder blocks are NOT reusable building assets and are not registered in any manifest.",
         "proposal": "Procedural low-poly house placeholders (wall rectangle + inset gable-roof trapezoid) placed inside the existing settlement ring placeholder; warm-grey walls, red-brown / dark-grey roofs; 14 placeholders sampled deterministically inside an ellipse. No door/window/roof modules; building kit assets replace these later.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2n-m8-harness (copy of p2m-m8; village placeholders drawn in main.gd)",
         "harness_snapshot": "harness/godot-harness-p2n-m8/",
         "village_params": {"seed": 20261229, "count": 14, "ring_center_world": [-820.0, -460.0],
                            "ring_rx_world": 389.0, "ring_ry_world": 173.0,
                            "house_width_world": [30.0, 44.0], "house_depth_world": [26.0, 38.0],
                            "note": "house plane size follows demo visual scale 30-45 px; position/spacing are PROPOSED placeholder, not final settlement layout"},
         "layout_source": "D:/kudi-godot/map-pilot05-p2j-m8-harness/forest-layout.json (P2j, 770 sprites); layout unchanged",
         "placed": 770, "placeholders": 14, "texture_mem_bytes": 106032128,
         "draw_calls": {"map-fit": 1569, "out-2x": 409, "village": 245, "village-wide": 595, "field-upper": 175},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.633, "village": 6.633, "village-wide": 6.733, "field-upper": 6.533},
         "open_items": "正式聚落位置/规模/人口须接模拟层，画面层不自行决定聚落兴衰；占位块被既有森林精灵穿插遮挡（分布层未避让聚落），正式分区接入后由布局避让；真实房屋走建筑模块套件 P0（墙体/门窗/屋顶），本轮占位块配色/朝向/平面均为 PROPOSED 临时口径；聚落房舍朝向、院落、围栏、公共建筑另接套件流程。"}
json.dump(stats, open(os.path.join(OUT, "p2n-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2n-m8-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
