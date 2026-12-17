# -*- coding: utf-8 -*-
"""p2z2 岸边装饰加密探针（CANDIDATE / PROPOSED）：在 p2z 岸带之上加密芦苇成丛 + 加少量浅滩岸石/碎石。

- 布局：`harness/m8_shore_decor_p2z2.py`（seed 20261232）在 p2r 862 节点之后追加：
  成丛芦苇 60 丛 121 株（`l3-reed-cattail-a` / `l3-reed-bundle-a`，丛内 5–12 px、丛心距既有 ≥14 px）+ 缩小版岸石 24 个
  （`l3-rock-scree-3q-b`，scale 0.34–0.52，water R<0.36，岸石间距 ≥80 px）；合计 1007 节点。
- 渲染：p2z harness 拷贝（`D:\\kudi-godot\\map-pilot05-p2z2-m8-harness`），仅换 ROOT/截图前缀与 forest-layout.json；
  shader（p2y 水材 + p2z 岸带）、贴图、阴影参数与 p2z 完全一致。

归档：截图、总览/近景拼图、p2z/p2z2/demo 对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2z2-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z2-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z2-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z2-{k}.png"), os.path.join(OUT, f"m8-p2z2-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z2-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z2-overview-sheet.png",
      "p2z2 shore decoration (clustered reeds + small shore rocks on p2z bank band) — overview")
stack([os.path.join(OUT, f"m8-p2z2-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2z2-maxzoom-sheet.png", "p2z2 shore decoration — max zoom-in")

# ---- 三栏对照：p2z（岸带无装饰加密）/ p2z2（成丛芦苇 + 岸石）/ demo 河岸 ----
BOX = (560, 420, 1000, 576)
aV = Image.open(os.path.join(OLD, "m8-p2z-river-bank.png")).convert("RGB").crop(BOX)
bV = Image.open(os.path.join(OUT, "m8-p2z2-river-bank.png")).convert("RGB").crop(BOX)
SC = 1.5
aV = aV.resize((int(aV.width * SC), int(aV.height * SC)), Image.LANCZOS)
bV = bV.resize((int(bV.width * SC), int(bV.height * SC)), Image.LANCZOS)
panels = [("p2z 上一轮（岸带已成形，岸边少装饰）", aV), ("p2z2 本轮（芦苇成丛 + 缩小版岸石/碎石）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((700, 430, 900, 600)).resize((bV.height, bV.height), Image.LANCZOS)
    panels.append(("demo 参考（岸边成丛芦苇/香蒲）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2z2-vs-p2z-shore-compare.png"))

# ---- 实测 ----
def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z-{k}.png")); b = arr(os.path.join(OUT, f"m8-p2z2-{k}.png"))
    d = luma(b) - luma(a); ad = np.abs(d)
    luma_check[k] = {"diff_mean": round(float(d.mean()), 5), "abs_mean": round(float(ad.mean()), 5),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_absdiff_gt_0.02": int((ad > 0.02).sum()), "px_absdiff_gt_0.05": int((ad > 0.05).sum())}

lay = json.load(open(os.path.join(ROOT, "M8-FOREST", "validation", "forest-layout-p2z2-stats.json"), encoding="utf-8"))
stats = {"schema": "p2z2-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "岸边装饰加密探针 p2z2：不改 shader/贴图/阴影，只在 p2r 862 节点布局之后追加成丛芦苇 60 丛 121 株 + 缩小版岸石 24 个（共 1007 节点）；"
                  "芦苇 id l3-reed-cattail-a / l3-reed-bundle-a，岸石 id l3-rock-scree-3q-b（scale 0.34–0.52）；新增节点 layer=shore / shore_rock。",
         "proposal": "密度/丛大小/岸石数量与尺度为探针初值 PROPOSED 待真人美术定版；芦苇/香蒲精灵本身为 AI 候选，未过真人双审核/法务。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2z2-m8-harness (copy of p2z-m8; ROOT/prefix; forest-layout.json = forest-layout-p2z2.json)",
         "harness_snapshot": "harness/godot-harness-p2z2-m8/",
         "layout": lay,
         "placed": 1007, "texture_mem_bytes": 107657728,
         "draw_calls": {"map-fit": 1885, "out-2x": 530, "village": 121, "village-wide": 597, "field-upper": 106, "river-bank": 220},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.567, "village": 6.500, "village-wide": 6.700, "field-upper": 6.500, "river-bank": 6.467},
         "luma_check_vs_p2z": luma_check,
         "open_items": "岸石复用碎石堆精灵缩小（非专用岸石素材）；岸边装饰密度/丛大小未定版；跨河桥/渡口仍为占位；岸带参数仍 PROPOSED 待美术定版。"}
json.dump(stats, open(os.path.join(OUT, "p2z2-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))
sids = list(meta.keys())
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json", "shadow-overlap-atten.json",
           "water_detail.png", "water_detail-meta.json", "water_detail_preview.png"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
for k in KEYS:
    print(k, json.dumps(luma_check[k], ensure_ascii=False))