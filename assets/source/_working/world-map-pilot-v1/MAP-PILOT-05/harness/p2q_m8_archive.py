# -*- coding: utf-8 -*-
"""岸线过渡植被探针（p2q）：沿水路边缘放矮丛占位；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

芦苇/香蒲专用精灵未出，当前复用现役矮灌木精灵做占位；植物种类/密度/色板/层次待美术定版。
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2q-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2q-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2q-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2q-{k}.png"), os.path.join(OUT, f"m8-p2q-{k}.png"))


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2q-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2q-overview-sheet.png",
      "Shore vegetation p2q — overview")
stack([os.path.join(OUT, f"m8-p2q-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2q-maxzoom-sheet.png", "Shore vegetation p2q — max zoom-in")

stats = {"schema": "p2q-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "Shoreline vegetation probe: place low-bush placeholders along the water edge to verify shoreline position, banding and spacing; dedicated reed/cattail sprites are a later asset task.",
         "proposal": "Deterministic sample on the water shallow-edge band (R 0.05–0.30) and adjacent grass; grass_w>0.60; min spacing 18 world px; avoid deep water (R>=0.30 and 3x3 neighbourhood R>=0.42), roads/shoulders, fields and the settlement ring. Reuses bush 3q-d/e as placeholder sprites.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2q-m8-harness (copy of p2p-m8; forest-layout.json swapped for p2q layout)",
         "harness_snapshot": "harness/godot-harness-p2q-m8/",
         "layout_source": "M8-FOREST/validation/forest-layout-p2q.json (862 sprites; derived from p2p 742)",
         "before_p2p": 742, "after_p2q": 862, "added_shore": 120,
         "post_check": {"shore_in_deep_water": 0, "shore_on_field": 0, "shore_on_road": 0, "shore_in_village": 0},
         "placed": 862, "placeholders": 14, "texture_mem_bytes": 106032128,
         "draw_calls": {"map-fit": 1753, "out-2x": 450, "village": 118, "village-wide": 522, "field-upper": 118, "river-bank": 169},
         "avg_frame_ms": {"map-fit": 8.033, "out-2x": 6.600, "village": 6.567, "village-wide": 6.633, "field-upper": 6.600, "river-bank": 6.633},
         "open_items": "芦苇/香蒲专用精灵未出，当前为矮丛占位；岸线植被种类/密度/色板/高低层次待真人美术定版；是否在岸坡保留裸土滩地由美术与模拟层决定；本轮未改地形/材质，阴影参数仍挂起。"}
json.dump(stats, open(os.path.join(OUT, "p2q-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2q-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2q-m8-harness", "forest-layout.json"),
             os.path.join(SNAP, "forest-layout.json"))

print("archived", sorted(os.listdir(OUT)))
