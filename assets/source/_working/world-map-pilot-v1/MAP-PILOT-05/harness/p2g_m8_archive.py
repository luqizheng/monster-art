# -*- coding: utf-8 -*-
"""P2g 阴影方向/贴合修正：引擎截图归档 + 对照图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p2g-m8-harness\shots"
P2F = os.path.join(ROOT, "validation", "godot", "p2f-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2g-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2g-m8")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2g-{k}.png"), os.path.join(OUT, f"m8-p2g-{k}.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def compare(old_rel, new, box, out_name, label_old, label_new):
    po = os.path.join(P2F, old_rel)
    pn = os.path.join(OUT, new)
    io = Image.open(po).convert("RGB").crop(box)
    im = Image.open(pn).convert("RGB").crop(box)
    ow, oh = io.size
    scale = 2
    cmp = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
    cd = ImageDraw.Draw(cmp)
    for i, (src, label) in enumerate([(io, label_old), (im, label_new)]):
        yy = 24 + i * (oh * scale + 24)
        cd.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
        cmp.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
    cmp.save(os.path.join(OUT, out_name))


compare("m8-p2f-maxzoom-grass.png", "m8-p2g-maxzoom-grass.png", (0, 0, 560, 576),
        "p2g-shadow-grass-compare-sheet.png", "P2f：阴影偏下、贴合不对", "P2g：阴影向右为主、纵向镜像、贴合树干")
compare("m8-p2f-maxzoom-rock-boundary.png", "m8-p2g-maxzoom-rock-boundary.png", (400, 0, 960, 400),
        "p2g-shadow-rock-compare-sheet.png", "P2f：碎石阴影偏下", "P2g：碎石阴影向右、短弱贴合")


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220)); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2g-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2g-overview-sheet.png",
      "P2g corrected shadow direction + trunk contact — overview")
stack([os.path.join(OUT, f"m8-p2g-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
      ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"],
      "m8-p2g-maxzoom-sheet.png", "P2g corrected shadows — max zoom-in")

stats = {"schema": "p2g-m8-godot-stats-v1", "status": "CANDIDATE",
         "proposal": "shadow flipped vertically, contact anchored to trunk; light vector right-dominant per demo; per-group weak shadow retained",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2g-m8-harness (copy of p2f-m8; shadow flip_v + contact anchor + revised light vector)",
         "harness_snapshot": "harness/godot-harness-p2g-m8/",
         "layout_source": "D:/kudi-godot/map-pilot05-p2e-m8-harness/forest-layout.json (P2e, seed 20261222); layout unchanged",
         "shadow_params": {"tree": {"offset_factor": [0.55, 0.28], "alpha": 0.32, "scale": 1.0, "flip_v": True},
                           "bush": {"offset_factor": [0.36, 0.18], "alpha": 0.22, "scale": 0.85, "flip_v": True},
                           "scree": {"offset_factor": [0.22, 0.10], "alpha": 0.14, "scale": 0.72, "flip_v": True}},
         "shadow_groups": {"broadleaf-3q-b/c": "tree", "conifer-3q-a/b": "tree", "cluster-3q-c": "tree",
                           "bush-3q-d/e": "bush", "rock-scree-3q-b": "scree"},
         "placed": 770, "texture_mem_bytes": 77631488,
         "draw_calls": {"map-fit": 616, "out-2x": 159, "maxzoom-grass": 56, "maxzoom-soil-boundary": 43, "maxzoom-rock-boundary": 24},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.667, "maxzoom-grass": 6.733, "maxzoom-soil-boundary": 6.700, "maxzoom-rock-boundary": 6.600},
         "textures": {}}
for rel in ["M4-SPRITES/validation/l3-rock-scree-3q-b-game-50px.png",
            "M4-SPRITES/validation/l3-bush-3q-d-game-36px-warm.png",
            "M4-SPRITES/validation/l3-bush-3q-e-game-32px-warm.png"]:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        im = Image.open(p)
        stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p2g-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2g-m8-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
