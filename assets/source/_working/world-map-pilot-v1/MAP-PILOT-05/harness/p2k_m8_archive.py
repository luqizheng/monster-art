# -*- coding: utf-8 -*-
"""L4 水系探针（p2k）：独立水路 mask + shader 深水/浅水混合 + 岸线软过渡。引擎截图归档 + 对照/拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

本探针只验证水体材质与岸线渲染口径，不创造最终水文事实；水路几何/带宽/位置为占位。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2k-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2k-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2k-m8")
WATER_MASK = os.path.join(ROOT, "M7-STITCH", "validation", "water-mask-2048x1152.png")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "river-mid", "pond-upper", "pond-lower"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2k-{k}.png"), os.path.join(OUT, f"m8-p2k-{k}.png"))
# 归档水文 mask 本体与离线可视化预览
shutil.copy2(WATER_MASK, os.path.join(OUT, "water-mask-2048x1152.png"))
shutil.copy2(os.path.join(ROOT, "M7-STITCH", "validation", "water-mask-preview.png"),
             os.path.join(OUT, "water-mask-preview.png"))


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


stack([os.path.join(OUT, f"m8-p2k-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2k-overview-sheet.png",
      "L4 water probe — overview")
stack([os.path.join(OUT, f"m8-p2k-{k}.png") for k in ["river-mid", "pond-upper", "pond-lower"]],
      ["max zoom-in: river mid", "max zoom-in: upper pond (rock shore)", "max zoom-in: lower pond (rock shore)"],
      "m8-p2k-maxzoom-sheet.png", "L4 water probe — max zoom-in")

stats = {"schema": "p2k-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L4 water probe: verify water material + soft shoreline blend in-engine; does NOT finalize hydrology geometry.",
         "proposal": "Independent water mask (R=coverage soft, G=depth shore->deep) layered on top of the three-terrain stitch; water color mixes shallow->deep by depth, shoreline blends by coverage; no ripples/reflection yet (pending art).",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2k-m8-harness (copy of p2j-m8; water mask + water blend added to stitch shader)",
         "harness_snapshot": "harness/godot-harness-p2k-m8/",
         "water_mask_source": "harness/m7_water_mask.py (seed 20261226, 2048x1152 base; world 4096x2304)",
         "palette_ref_demo": {"deep_rgb": [74, 99, 108], "shallow_rgb": [95, 123, 134], "source": "demo 1942x1214 抽样，仅调色起点"},
         "water_params": {"water_shallow": [0.373, 0.482, 0.525], "water_deep": [0.290, 0.388, 0.424],
                           "shoreline_blend": "mask R coverage softstep", "depth_channel": "mask G 0 shore -> 1 deep"},
         "layout_source": "D:/kudi-godot/map-pilot05-p2j-m8-harness/forest-layout.json (P2j, 770 sprites); layout unchanged",
         "placed": 770, "texture_mem_bytes": 87157760,
         "draw_calls": {"map-fit": 1541, "out-2x": 384, "river-mid": 120, "pond-upper": 15, "pond-lower": 18},
         "avg_frame_ms": {"map-fit": 8.033, "out-2x": 6.533, "river-mid": 6.667, "pond-upper": 6.633, "pond-lower": 6.533},
         "textures": {"water-mask-2048x1152.png": {"size": list(Image.open(WATER_MASK).size),
                     "bytes": os.path.getsize(WATER_MASK), "sha256": sha(WATER_MASK)}},
         "open_items": "最终水路几何/带宽/位置由模拟世界或地理数据提供；水面波纹、反光、岸线植被与水色定版待美术；当前 mask 为占位探针。"}
json.dump(stats, open(os.path.join(OUT, "p2k-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2k-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(WATER_MASK, os.path.join(SNAP, "water-mask-2048x1152.png"))

print("archived", sorted(os.listdir(OUT)))
