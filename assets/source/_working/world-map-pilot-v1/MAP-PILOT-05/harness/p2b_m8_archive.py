# -*- coding: utf-8 -*-
"""P2b 全林 3/4 视角探针：引擎截图归档 + 对照图 + 统计 + harness 快照（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p2b-m8-harness\shots"
P1E = os.path.join(ROOT, "validation", "godot", "p1e-soil")
OUT = os.path.join(ROOT, "validation", "godot", "p2b-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2b-m8")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2b-{k}.png"), os.path.join(OUT, f"m8-p2b-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 对照图：P1e 全俯视 vs P2b 全林 3/4，同取景近景
po = os.path.join(P1E, "m8-p1e-maxzoom-grass.png")
pn = os.path.join(OUT, "m8-p2b-maxzoom-grass.png")
box = (0, 0, 560, 576)
io = Image.open(po).convert("RGB").crop(box)
im = Image.open(pn).convert("RGB").crop(box)
ow, oh = io.size
scale = 2
cmp = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
cd = ImageDraw.Draw(cmp)
for i, (src, label) in enumerate([(io, "P1e：全俯视模板"), (im, "P2b：针叶/林团/灌木E + 1/3 阔叶 改 3/4 露树干")]):
    yy = 24 + i * (oh * scale + 24)
    cd.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
    cmp.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
cmp.save(os.path.join(OUT, "p2b-topdown-vs-3q-compare-sheet.png"))


# 2) 总览拼图
def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2b-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2b-overview-sheet.png",
      "P2b unified 3/4 forest — overview")
stack([os.path.join(OUT, f"m8-p2b-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"],
      "m8-p2b-maxzoom-sheet.png", "P2b unified 3/4 forest — max zoom-in")

# 3) stats
anchor = json.load(open(os.path.join(OUT, "p2b-anchor-measure.json"), encoding="utf-8"))
stats = {"schema": "p2b-m8-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2b-m8-harness (copy of p2-anchor; conifers/cluster/bush-e + 1/3 broadleaf → 3q, contact anchor)",
         "harness_snapshot": "harness/godot-harness-p2b-m8/",
         "layout_source": "M8-FOREST/validation/forest-layout.json (seed 20261222); rules in p2b-m8-layout-swap-stats.json",
         "anchor_convention": "CONFIRMED: root = trunk contact for 3/4 sprites; top-down keep center anchor; offsets in p2b-anchor-measure.json",
         "placed": 770, "texture_mem_bytes": 77612544,
         "draw_calls": {"map-fit": 682, "out-2x": 181, "maxzoom-grass": 72, "maxzoom-soil-boundary": 53, "maxzoom-rock-boundary": 26},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.700, "maxzoom-grass": 6.733, "maxzoom-soil-boundary": 6.633, "maxzoom-rock-boundary": 6.700},
         "anchor_offsets_px": {sid: info["sprite_offset_to_contact_at_center"] for sid, info in anchor["sprites"].items()},
         "textures": {}}
for rel in ["M4-SPRITES/validation/l3-tree-conifer-3q-a-game-64px-warm.png",
            "M4-SPRITES/validation/l3-tree-conifer-3q-b-game-60px-warm.png",
            "M4-SPRITES/validation/l3-forest-cluster-3q-c-game-144px-warm.png",
            "M4-SPRITES/validation/l3-bush-3q-e-game-32px-warm.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p2b-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 4) 快照
os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2b-m8-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
