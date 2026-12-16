# -*- coding: utf-8 -*-
"""P2 3/4 树接入 M8 林带复测：引擎截图归档 + 对照图 + 统计 + harness 代码快照（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p2-m8-harness\shots"
P1E = os.path.join(ROOT, "validation", "godot", "p1e-soil")
OUT = os.path.join(ROOT, "validation", "godot", "p2-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2-m8")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2-{k}.png"), os.path.join(OUT, f"m8-p2-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 对照图：P1e（全俯视树冠）vs P2（1/3 阔叶替换为 3/4 露树干模板），同取景近景
po = os.path.join(P1E, "m8-p1e-maxzoom-grass.png")
pn = os.path.join(OUT, "m8-p2-maxzoom-grass.png")
box = (0, 0, 560, 576)
io = Image.open(po).convert("RGB").crop(box)
im = Image.open(pn).convert("RGB").crop(box)
ow, oh = io.size
scale = 2
sheet = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, (src, label) in enumerate([(io, "P1e：全俯视树冠（无树干）"),
                                  (im, "P2：1/3 阔叶替换为 3/4 露树干模板（rot=0 朝南）")]):
    yy = 24 + i * (oh * scale + 24)
    d.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
    sheet.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
sheet.save(os.path.join(OUT, "p2-m8-topdown-vs-3q-compare-sheet.png"))


# 2) 总览拼图
def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2-overview-sheet.png",
      "P2 mixed 3/4 broadleaf (108/324 broadleaf swapped) — overview")
stack([os.path.join(OUT, f"m8-p2-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"],
      "m8-p2-maxzoom-sheet.png", "P2 mixed 3/4 broadleaf — max zoom-in (zoom 1.0 = game max zoom-in)")

# 3) stats
stats = {"schema": "p2-m8-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576",
         "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2-m8-harness (copy of p1e-soil-harness; 1/3 broadleaf swapped to 3q-b/3q-c; grass/rock/soil/light unchanged)",
         "harness_snapshot": "harness/godot-harness-p2-m8/",
         "layout_source": "M8-FOREST/validation/forest-layout.json (seed 20261222); swap rule: broadleaf every 3rd, alternate 3q-b/3q-c, rot=0",
         "placed": 770, "texture_mem_bytes": 77262848,
         "draw_calls": {"map-fit": 682, "out-2x": 180, "maxzoom-grass": 73, "maxzoom-soil-boundary": 52, "maxzoom-rock-boundary": 26},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.500, "maxzoom-grass": 6.667, "maxzoom-soil-boundary": 6.667, "maxzoom-rock-boundary": 6.600},
         "textures": {}}
for rel in ["M4-SPRITES/validation/l3-tree-broadleaf-3q-b-game-64px-warm.png",
            "M4-SPRITES/validation/l3-tree-broadleaf-3q-c-game-68px-warm.png",
            "T1-TRANSITION/validation/soil-farm_soil-detail-512-v3-candidate.png",
            "M3-ROCK/validation/rock-rock_ground_02-detail-2048-candidate.png",
            "M1-SOURCE-LIB/validation/grass-p1-detail-2048-candidate.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p2-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 4) harness 代码快照（不含 textures/sprites 与 layout）
os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2-m8-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
print(json.dumps(stats["textures"], ensure_ascii=False, indent=1))
