# -*- coding: utf-8 -*-
"""p2r 岸线专用精灵对照：新生成的芦苇/香蒲候选精灵替换 p2q 岸线占位灌木（CANDIDATE / PROPOSED）。

位置/避让/间距与 p2q 一致；仅替换岸线节点精灵。本归档把对照截图、统计与 harness 快照入库，
不代签批准：新芦苇/香蒲为 AI 候选，待真人美术双审核与法务许可复核。
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2r-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2r-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2r-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2r-{k}.png"), os.path.join(OUT, f"m8-p2r-{k}.png"))

# 对照表（p2q 矮丛占位 vs p2r 新芦苇）
p2q_shot = r"D:\kudi-godot\map-pilot05-p2q-m8-harness\shots\m8-p2q-river-bank.png"
if os.path.exists(p2q_shot):
    a = Image.open(p2q_shot).convert("RGB"); b = Image.open(os.path.join(NEW, "m8-p2r-river-bank.png")).convert("RGB")
    w, h = a.size
    cmp = Image.new("RGB", (w, h * 2 + 30), (24, 24, 24)); dr = ImageDraw.Draw(cmp)
    cmp.paste(a, (0, 14)); cmp.paste(b, (0, h + 30))
    dr.text((10, 2), "p2q: bush placeholders (before)", fill=(230, 230, 230), font=FONT)
    dr.text((10, h + 16), "p2r: new reed/cattail candidates (after)", fill=(230, 230, 230), font=FONT)
    cmp.save(os.path.join(OUT, "p2r-vs-p2q-riverbank.png"))

stats = {"schema": "p2r-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "Engine comparison: replace p2q shore placeholder bushes with newly generated reed/cattail candidate sprites; positions, spacing and avoidance unchanged.",
         "proposal": "Two new sprites generated via text-to-image on transparent background, post-processed with the existing trim/premult/warm pipeline; shore nodes re-target to l3-reed-cattail-a (45%) / l3-reed-bundle-a (55%).",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2r-m8-harness (copy of p2q-m8; forest-layout.json swapped for p2r layout)",
         "harness_snapshot": "harness/godot-harness-p2r-m8/",
         "layout_source": "M8-FOREST/validation/forest-layout-p2r.json (862 sprites; derived from p2q 862)",
         "shore_replaced": 120,
         "post_check": {"shore_in_deep_water": 0, "shore_on_field": 0, "shore_on_road": 0, "shore_in_village": 0},
         "placed": 862, "texture_mem_bytes": 106066432,
         "draw_calls": {"map-fit": 1753, "out-2x": 450, "village": 120, "village-wide": 520, "field-upper": 118, "river-bank": 170},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.633, "village": 6.533, "village-wide": 6.600, "field-upper": 6.600, "river-bank": 6.900},
         "open_items": "新芦苇/香蒲为 AI 生成候选，未通过真人美术双审核，商用许可/登记口径待真人/法务复核；种类/密度/色板/高低层次待定版；阴影参数仍挂起；岸坡裸土滩地口径待定。"}
json.dump(stats, open(os.path.join(OUT, "p2r-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2r-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2r-m8-harness", "forest-layout.json"),
             os.path.join(SNAP, "forest-layout.json"))

print("archived", sorted(os.listdir(OUT)))
