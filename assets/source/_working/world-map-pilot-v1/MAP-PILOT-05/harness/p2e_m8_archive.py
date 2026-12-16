# -*- coding: utf-8 -*-
"""P2e 碎石细碎化：引擎截图归档 + 对照图 + 统计 + harness 快照（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p2e-m8-harness\shots"
P2D = os.path.join(ROOT, "validation", "godot", "p2d-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2e-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2e-m8")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2e-{k}.png"), os.path.join(OUT, f"m8-p2e-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 对照图：P2d 旧磐石堆 vs P2e 新碎石（岩界取景）
po = os.path.join(P2D, "m8-p2d-maxzoom-rock-boundary.png")
pn = os.path.join(OUT, "m8-p2e-maxzoom-rock-boundary.png")
box = (400, 0, 960, 400)
io = Image.open(po).convert("RGB").crop(box)
im = Image.open(pn).convert("RGB").crop(box)
ow, oh = io.size
scale = 2
cmp = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
cd = ImageDraw.Draw(cmp)
for i, (src, label) in enumerate([(io, "P2d：磐石堆（大块岩石）"), (im, "P2e：零碎小碎石，无巨石")]):
    yy = 24 + i * (oh * scale + 24)
    cd.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
    cmp.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
cmp.save(os.path.join(OUT, "p2e-rock-boulder-vs-scree-compare-sheet.png"))


# 2) 总览拼图
def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2e-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2e-overview-sheet.png",
      "P2d forest with fragmented scree (rock F redone) — overview")
stack([os.path.join(OUT, f"m8-p2e-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"],
      "m8-p2e-maxzoom-sheet.png", "P2e fragmented scree — max zoom-in")

# 3) stats：合并各批锚点测量
anchor_offsets = {}
for rel in [os.path.join("p2-anchor", "p2-anchor-measure.json"),
            os.path.join("p2b-m8", "p2b-anchor-measure.json"),
            os.path.join("p2c-m8", "p2c-anchor-measure.json"),
            os.path.join("p2e-m8", "p2e-anchor-measure.json")]:
    ap = os.path.join(ROOT, "validation", "godot", rel)
    if os.path.exists(ap):
        a = json.load(open(ap, encoding="utf-8"))
        for sid, info in a["sprites"].items():
            anchor_offsets[sid] = info["sprite_offset_to_contact_at_center"]

stats = {"schema": "p2e-m8-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2e-m8-harness (copy of p2d-m8; rock-pile-f → scree-3q-b, contact anchor)",
         "harness_snapshot": "harness/godot-harness-p2e-m8/",
         "layout_source": "D:/kudi-godot/map-pilot05-p2d-m8-harness/forest-layout.json (P2d, seed 20261222); rules in p2e-m8-layout-swap-stats.json",
         "anchor_convention": "CONFIRMED: root = trunk/contact for 3/4 sprites; offsets merged from p2/p2b/p2c/p2e anchor measure",
         "placed": 770, "texture_mem_bytes": 77631488,
         "draw_calls": {"map-fit": 616, "out-2x": 168, "maxzoom-grass": 66, "maxzoom-soil-boundary": 47, "maxzoom-rock-boundary": 24},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.600, "maxzoom-grass": 6.567, "maxzoom-soil-boundary": 6.500, "maxzoom-rock-boundary": 6.700},
         "anchor_offsets_px": anchor_offsets,
         "textures": {}}
for rel in ["M4-SPRITES/validation/l3-rock-scree-3q-b-game-50px.png",
            "M4-SPRITES/validation/l3-rock-scree-3q-a-game-50px.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p2e-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 4) 快照
os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2e-m8-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
