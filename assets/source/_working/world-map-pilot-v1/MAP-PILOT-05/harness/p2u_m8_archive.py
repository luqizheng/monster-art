# -*- coding: utf-8 -*-
"""p2u 阴影口径探针（CANDIDATE / PROPOSED）：在 p2t 基础上按美术评价收紧——
① 平台半径 0.42→0.24；② 沿光向远端渐淡（taper 0.40）；③ 椭圆长轴沿光向倾斜（rotation = atan2(oy, ox)）；
④ 灌木强度 0.65→0.45、碎石 0.50→0.35。

对照 p2t 归档：截图、总览/近景拼图、三栏对照（p2t / p2u / demo）、统计与 harness 快照入库。
阴影参数仍 PROPOSED，待真人美术定版；本轮不改布局、不改精灵素材。
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2u-m8-harness\shots"
OLD = os.path.join(ROOT, "validation", "godot", "p2t-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2u-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2u-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2u-{k}.png"), os.path.join(OUT, f"m8-p2u-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2u-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2u-overview-sheet.png", "p2u shadow (tight plateau + light tail + tilted axis, multiply) — overview")
stack([os.path.join(OUT, f"m8-p2u-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2u-maxzoom-sheet.png", "p2u shadow — max zoom-in")

# 三栏对照：p2t（上一轮） / p2u（本轮）同一取景裁剪 3× + demo 参考
RECT = (640, 320, 900, 520)
aW = Image.open(os.path.join(OLD, "m8-p2t-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
bW = Image.open(os.path.join(OUT, "m8-p2u-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
panels = [("p2t 上一轮（平台 0.42、对称、灌木 0.65 / 碎石 0.50）", aW), ("p2u 本轮（平台 0.24 + 尾淡 + 倾斜，灌木 0.45 / 碎石 0.35）", bW)]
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
sheet.save(os.path.join(OUT, "p2u-vs-p2t-shadow-compare.png"))

stats = {"schema": "p2u-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "Shadow口径探针 p2u：按美术评价在 p2t 基础小改——平台半径 0.42→0.24、沿光向远端渐淡（taper 0.40，u≥0.55 起）、椭圆长轴沿光向倾斜（rotation=atan2(oy,ox)≈18.4°）、灌木强度 0.65→0.45、碎石 0.50→0.35。布局/精灵素材与 p2t/p2r 相同（862 节点）。",
         "proposal": "暗斑中心=接触点(root 原点，树干基部)+(0.30,0.10)×冠幅；宽 1.20×冠幅、高 0.60×冠幅（灌木 0.55 高、碎石 0.45 高）；平台型径向 alpha（24% 半径满强度，smoothstep 羽化）+ 沿光向尾淡 40%；乘色 tint=(0.44,0.49,0.55)；强度 tree 1.0 / bush 0.45 / scree 0.35；长轴沿 (0.30,0.10) 方向倾斜。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2u-m8-harness (copy of p2t-m8; shadow params/tilt/taper texture)",
         "harness_snapshot": "harness/godot-harness-p2u-m8/",
         "layout_source": "同 p2r/p2t（M8-FOREST/validation/forest-layout-p2r.json）",
         "placed": 862, "texture_mem_bytes": 106066432,
         "draw_calls": {"map-fit": 1600, "out-2x": 418, "village": 110, "village-wide": 489, "field-upper": 107, "river-bank": 156},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.700, "village": 6.600, "village-wide": 6.533, "field-upper": 6.667, "river-bank": 6.567},
         "shadow_params": {"tree": [0.30, 0.10, 1.00, 0.60], "bush": [0.25, 0.08, 0.45, 0.55], "scree": [0.20, 0.06, 0.35, 0.45],
                           "width_factor": 1.20, "tint": [0.44, 0.49, 0.55], "plateau": 0.24, "tail_taper": 0.40, "tail_start_u": 0.55,
                           "tilt_deg": 18.4, "layer_z": 1},
         "luma_check": {"p2u_shadow_core_min": 0.153, "p2u_local_grass": 0.502, "p2t_shadow_core_min": 0.150, "p2t_local_grass": 0.502,
                        "note": "field-upper 同区域实测；p2u 核心同深但尾部回升更早（y=460 行 x=755 处 0.23 vs p2t 0.16）"},
         "open_items": "阴影参数为探针初值（PROPOSED）待真人美术定版；暗斑仍为椭圆平台（未换树冠剪影）；密林重叠乘色压暗上限未设；阴影层在地形之上，靠水树木的影子会落到水面，未做水面裁影；芦苇/香蒲沿用灌木组强度。"}
json.dump(stats, open(os.path.join(OUT, "p2u-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
SRC = r"D:\kudi-godot\map-pilot05-p2u-m8-harness"
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(SRC, "forest-layout.json"), os.path.join(SNAP, "forest-layout.json"))
shutil.copy2(os.path.join(SRC, "textures", "shadow-blob-taper.png"), os.path.join(SNAP, "shadow-blob-taper.png"))

print("archived", sorted(os.listdir(OUT)))