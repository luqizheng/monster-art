# -*- coding: utf-8 -*-
"""L3 林带补密探针（p2p）：在 p2o 避让可行域内按密度加权补抽乔木/灌木；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

补密数量/密度权重为探针初值；碎石不补发；是否补足避让损失由正式分区接模拟层后决定。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2p-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2p-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2p-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2p-{k}.png"), os.path.join(OUT, f"m8-p2p-{k}.png"))


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2p-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2p-overview-sheet.png",
      "L3 repopulation p2p — overview")
stack([os.path.join(OUT, f"m8-p2p-{k}.png") for k in ["village", "village-wide", "field-upper"]],
      ["max zoom-in: village (no trees in ring)", "zoom 0.5: village cluster", "max zoom-in: fields (no trees inside)"],
      "m8-p2p-maxzoom-sheet.png", "L3 repopulation p2p — max zoom-in")

stats = {"schema": "p2p-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L3 repopulation inside the p2o avoidance feasible region: add trees/bushes back where they still fit grass, re-avoiding water/road/fields/settlement; verify fuller tree cover in-engine. Rocks are not repopulated this round.",
         "proposal": "Deterministic fBm-density-weighted draw on a 60000-point uniform pool; min spacing tree 24 / bush 32 world px; templates reuse the active 3q set; conifer/broadleaf split follows M8 conifer_score. Field soft-edge margin threshold 0.15; road shoulder margin 14 world px; settlement ring keeps bushes only.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2p-m8-harness (copy of p2o-m8; forest-layout.json swapped for p2p-repopulated layout)",
         "harness_snapshot": "harness/godot-harness-p2p-m8/",
         "layout_source": "M8-FOREST/validation/forest-layout-p2p.json (742 sprites; derived from p2o 622)",
         "before_p2o": 770, "after_p2o": 622, "after_p2p": 742,
         "added": {"trees": 90, "bushes": 30},
         "post_check": {"on_road": 0, "on_field": 0, "on_water": 0, "non_bush_in_village": 0},
         "placed": 742, "placeholders": 14, "texture_mem_bytes": 106032128,
         "draw_calls": {"map-fit": 1513, "out-2x": 368, "village": 111, "village-wide": 423, "field-upper": 118},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.700, "village": 6.600, "village-wide": 6.500, "field-upper": 6.667},
         "open_items": "补密数量/密度权重为探针初值，待真人美术定版；碎石未补发；可行域内是否补足避让损失、林带饱满度目标由正式分区接模拟层后决定；本轮未改地形/材质，阴影参数仍挂起。"}
json.dump(stats, open(os.path.join(OUT, "p2p-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2p-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2p-m8-harness", "forest-layout.json"),
             os.path.join(SNAP, "forest-layout.json"))

print("archived", sorted(os.listdir(OUT)))
