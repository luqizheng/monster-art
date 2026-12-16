# -*- coding: utf-8 -*-
"""P2 落地锚点校准：引擎截图归档 + 单精灵锚点示意 + 统计 + harness 快照（CANDIDATE）。"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = r"D:\kudi-godot\map-pilot05-p2-anchor-harness\shots"
PREV = os.path.join(ROOT, "validation", "godot", "p2-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2-anchor")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2-anchor")
os.makedirs(OUT, exist_ok=True)
KEYS = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2a-{k}.png"), os.path.join(OUT, f"m8-p2a-{k}.png"))

measure = json.load(open(os.path.join(OUT, "p2-anchor-measure.json"), encoding="utf-8"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 单精灵锚点示意：左=画布中心锚定（现状），右=着地锚点锚定（contact 对齐 root）
CELL = 220
rows = []
for sid, info in measure["sprites"].items():
    fn = {"l3-tree-broadleaf-3q-b": "l3-tree-broadleaf-3q-b-game-64px-warm.png",
          "l3-tree-broadleaf-3q-c": "l3-tree-broadleaf-3q-c-game-68px-warm.png"}[sid]
    spr = Image.open(os.path.join(ROOT, "M4-SPRITES", "validation", fn)).convert("RGBA")
    canvas = info["canvas"]
    ox, oy = info["sprite_offset_to_contact_at_center"]
    contact = info["contact"]
    crown = info["crown_centroid"]

    def panel(shift):
        bg = Image.new("RGBA", (CELL, CELL), (126, 166, 78, 255))
        d = ImageDraw.Draw(bg)
        # 细网格
        for gx in range(0, CELL, 20):
            d.line([(gx, 0), (gx, CELL)], fill=(110, 150, 66, 90))
        for gy in range(0, CELL, 20):
            d.line([(0, gy), (CELL, gy)], fill=(110, 150, 66, 90))
        cx = cy = CELL / 2
        if shift:
            # contact 像素对齐 root 十字：直接按 contact 坐标放置，不做画布内仿射（避免裁顶）
            px = int(round(cx - contact[0])); py = int(round(cy - contact[1]))
        else:
            px = int(cx - canvas / 2); py = int(cy - canvas / 2)
        bg.alpha_composite(spr, (px, py))
        # root 十字
        d.line([(cx - 12, cy), (cx + 12, cy)], fill=(255, 80, 80, 255), width=2)
        d.line([(cx, cy - 12), (cx, cy + 12)], fill=(255, 80, 80, 255), width=2)
        return bg.convert("RGB")

    rows.append((sid, panel(False), panel(True)))

sheet = Image.new("RGB", (CELL * 2 + 24, 40 + len(rows) * (CELL + 26)), (24, 24, 24))
d = ImageDraw.Draw(sheet)
d.text((8, 8), "左：中心锚定（现状，root=画布中心）  右：着地锚点（root=树干 contact，北移 %g px）" % abs(measure["sprites"]["l3-tree-broadleaf-3q-b"]["sprite_offset_to_contact_at_center"][1]), fill=(240, 240, 240))
for i, (sid, left, right) in enumerate(rows):
    yy = 40 + i * (CELL + 26)
    d.text((8, yy), sid, fill=(220, 220, 220))
    sheet.paste(left, (8, yy + 18))
    sheet.paste(right, (16 + CELL, yy + 18))
sheet.save(os.path.join(OUT, "p2-anchor-convention-sheet.png"))

# 2) 俯视/旧锚点 vs 着地锚点 近景对照
po = os.path.join(PREV, "m8-p2-maxzoom-grass.png")
pn = os.path.join(OUT, "m8-p2a-maxzoom-grass.png")
box = (0, 0, 560, 576)
io = Image.open(po).convert("RGB").crop(box)
im = Image.open(pn).convert("RGB").crop(box)
ow, oh = io.size
scale = 2
cmp = Image.new("RGB", (ow * scale, 30 + 2 * (oh * scale + 24)), (24, 24, 24))
cd = ImageDraw.Draw(cmp)
for i, (src, label) in enumerate([(io, "现状：中心锚定"), (im, "着地锚点：contact 对齐 root（北移 31 px）")]):
    yy = 24 + i * (oh * scale + 24)
    cd.text((8, i * (oh * scale + 24) + 6), label, fill=(240, 240, 240))
    cmp.paste(src.resize((ow * scale, oh * scale), Image.NEAREST), (0, yy))
cmp.save(os.path.join(OUT, "p2-anchor-centered-vs-contact-sheet.png"))

# 3) stats
stats = {"schema": "p2-anchor-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2-anchor-harness (copy of p2-m8; 3q-b/c apply contact-anchor offset)",
         "harness_snapshot": "harness/godot-harness-p2-anchor/",
         "anchor_convention": "PROPOSED: root = trunk contact point; offsets measured in p2-anchor-measure.json; top-down sprites keep center anchor",
         "anchor_offsets_px": {sid: info["sprite_offset_to_contact_at_center"] for sid, info in measure["sprites"].items()},
         "placed": 770, "texture_mem_bytes": 77262848,
         "draw_calls": {"map-fit": 682, "out-2x": 181, "maxzoom-grass": 73, "maxzoom-soil-boundary": 52, "maxzoom-rock-boundary": 26},
         "avg_frame_ms": {"map-fit": 8.033, "out-2x": 6.533, "maxzoom-grass": 6.733, "maxzoom-soil-boundary": 6.533, "maxzoom-rock-boundary": 6.733},
         "textures": {}}
for rel in ["M4-SPRITES/validation/l3-tree-broadleaf-3q-b-game-64px-warm.png",
            "M4-SPRITES/validation/l3-tree-broadleaf-3q-c-game-68px-warm.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p2-anchor-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 4) 快照
os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2-anchor-harness", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
