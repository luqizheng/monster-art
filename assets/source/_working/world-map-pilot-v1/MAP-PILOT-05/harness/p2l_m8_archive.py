# -*- coding: utf-8 -*-
"""L5 路网探针（p2l）：路网路径 mask + shader 土路材质渲染；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

本轮只验证路网路径驱动的土路材质与软边衔接；聚落/房屋由独立建筑套件另接，本轮不造建筑。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2l-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2l-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2l-m8")
ROAD_MASK = os.path.join(ROOT, "M7-STITCH", "validation", "road-mask-2048x1152.png")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "road-main", "road-ring", "road-branch-west"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2l-{k}.png"), os.path.join(OUT, f"m8-p2l-{k}.png"))
shutil.copy2(ROAD_MASK, os.path.join(OUT, "road-mask-2048x1152.png"))
shutil.copy2(os.path.join(ROOT, "M7-STITCH", "validation", "road-mask-preview.png"),
             os.path.join(OUT, "road-mask-preview.png"))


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


stack([os.path.join(OUT, f"m8-p2l-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2l-overview-sheet.png",
      "L5 road probe — overview")
stack([os.path.join(OUT, f"m8-p2l-{k}.png") for k in ["road-main", "road-ring", "road-branch-west"]],
      ["max zoom-in: main road", "max zoom-in: settlement ring", "max zoom-in: west branch"],
      "m8-p2l-maxzoom-sheet.png", "L5 road probe — max zoom-in")

stats = {"schema": "p2l-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L5 road probe: verify path-mask-driven dirt road material and soft edge blend in-engine; settlement buildings are out of scope (building kit separately).",
         "proposal": "Independent road mask (R=road coverage soft, G=surface wear 0 edge->1 center) layered above water; dirt color mixes edge->center by wear, edges blend by coverage; no bridges/fords yet.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2l-m8-harness (copy of p2k-m8; road mask + road blend added to stitch shader)",
         "harness_snapshot": "harness/godot-harness-p2l-m8/",
         "road_mask_source": "harness/m7_road_mask.py (seed 20261227, 2048x1152 base; world 4096x2304)",
         "palette_ref_demo": {"road_median_rgb": [173, 151, 76], "note": "demo 抽样混入麦田，仅暖棕偏黄起点，待美术定版"},
         "road_params": {"road_edge": [0.553, 0.470, 0.294], "road_center": [0.678, 0.592, 0.298],
                          "main_halfwidth_base_px": 11.0, "branch_halfwidth_base_px": 8.0, "ring_halfwidth_base_px": 8.0,
                          "surface_wear_channel": "mask G 0 edge -> 1 center"},
         "layout_source": "D:/kudi-godot/map-pilot05-p2j-m8-harness/forest-layout.json (P2j, 770 sprites); layout unchanged",
         "placed": 770, "texture_mem_bytes": 96594944,
         "draw_calls": {"map-fit": 1541, "out-2x": 384, "road-main": 136, "road-ring": 217, "road-branch-west": 24},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.700, "road-main": 6.633, "road-ring": 6.600, "road-branch-west": 6.767},
         "textures": {"road-mask-2048x1152.png": {"size": list(Image.open(ROAD_MASK).size),
                     "bytes": os.path.getsize(ROAD_MASK), "sha256": sha(ROAD_MASK)}},
         "open_items": "正式路网须接模拟层路网 mask，不在画面层自行决定聚落兴衰与走向；土路色板/路面纹理/辙印/桥梁渡口待美术定版；聚落房屋由建筑模块套件另接；当前路径与环路为占位探针。"}
json.dump(stats, open(os.path.join(OUT, "p2l-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2l-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(ROAD_MASK, os.path.join(SNAP, "road-mask-2048x1152.png"))

print("archived", sorted(os.listdir(OUT)))
