# -*- coding: utf-8 -*-
"""p2t 阴影口径探针：贴地平台型暗斑 × 乘色（保留草纹）+ 独立阴影层（CANDIDATE / PROPOSED）。

对照 p2r（旧口径）归档：截图、总览/近景拼图、前后对照、统计与 harness 快照入库。
阴影参数仍 PROPOSED，待真人美术定版；本轮不改布局、不改精灵素材。
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2t-m8-harness\shots"
OLD = os.path.join(ROOT, "validation", "godot", "p2r-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2t-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2t-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2t-{k}.png"), os.path.join(OUT, f"m8-p2t-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2t-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2t-overview-sheet.png", "p2t shadow (grounded plateau blob x multiply) — overview")
stack([os.path.join(OUT, f"m8-p2t-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2t-maxzoom-sheet.png", "p2t shadow — max zoom-in")

# 前后对照：p2r（旧） vs p2t（新）同一取景裁剪 3× + demo 参考（如可读）
RECT = (640, 320, 900, 520)
aW = Image.open(os.path.join(OLD, "m8-p2r-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
bW = Image.open(os.path.join(OUT, "m8-p2t-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
panels = [("p2r 旧口径（偏上、偏淡）", aW), ("p2t 新口径（贴地、平台暗斑×乘色）", bW)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((990, 300, 1160, 470)).resize((600, 600), Image.LANCZOS)
    panels.append(("demo 参考（孤立树）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
sheet = Image.new("RGB", (W, 650), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2t-shadow-before-after.png"))

stats = {"schema": "p2t-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "Shadow口径探针 p2t：贴地平台型暗斑 × 乘色（保留草纹）+ 独立阴影层（z=1，低于全部精灵）。布局/精灵素材与 p2r 相同（862 节点），仅改阴影定位、贴图、混合与层序。",
         "proposal": "暗斑中心=接触点(root 原点，树干基部)+(0.30,0.10)×冠幅；宽 1.20×冠幅、高 0.60×冠幅；平台型径向 alpha（42% 半径满强度，smoothstep 羽化）；乘色 tint=(0.44,0.49,0.55)，强度 tree 1.0/bush 0.65/scree 0.50；不再叠加 sprite anchor，不再使用镜像轮廓。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2t-m8-harness (copy of p2r-m8; shadow params/placement/blend + shadow.gdshader + shadow-blob-plateau.png)",
         "harness_snapshot": "harness/godot-harness-p2t-m8/",
         "layout_source": "同 p2r（M8-FOREST/validation/forest-layout-p2r.json）",
         "placed": 862, "texture_mem_bytes": 106066432,
         "draw_calls": {"map-fit": 1600, "out-2x": 411, "village": 107, "village-wide": 483, "field-upper": 104, "river-bank": 155},
         "avg_frame_ms": {"map-fit": 8.000, "out-2x": 6.600, "village": 6.533, "village-wide": 6.567, "field-upper": 6.700, "river-bank": 6.667},
         "shadow_params": {"tree": [0.30, 0.10, 1.00, 0.60], "bush": [0.25, 0.08, 0.65, 0.55], "scree": [0.20, 0.06, 0.50, 0.45],
                           "width_factor": 1.20, "tint": [0.44, 0.49, 0.55], "plateau": 0.42, "layer_z": 1},
         "open_items": "阴影参数为探针初值（PROPOSED）待真人美术定版；暗斑形态为椭圆平台（未用冠形剪影模糊）；密林重叠乘色的压暗上限未设；层序改为独立阴影层后 z 排序与遮挡关系仍为探针口径；未改动精灵素材与布局。"}
json.dump(stats, open(os.path.join(OUT, "p2t-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
SRC = r"D:\kudi-godot\map-pilot05-p2t-m8-harness"
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(SRC, "forest-layout.json"), os.path.join(SNAP, "forest-layout.json"))
shutil.copy2(os.path.join(SRC, "textures", "shadow-blob-plateau.png"), os.path.join(SNAP, "shadow-blob-plateau.png"))

print("archived", sorted(os.listdir(OUT)))