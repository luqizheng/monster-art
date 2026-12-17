# -*- coding: utf-8 -*-
"""p2z6 跨河桥/渡口占位探针 v4（CANDIDATE / PROPOSED）：在 p2z5 上做两处低成本修正。

- 栏杆/立柱随桥头覆盖淡入淡出：`rail_fade=smoothstep(0.16,0.50,wsub)`，避免栏杆色带在水线处硬切。
- 立柱从“横贯栏杆带的周期压暗”改为栏杆外半幅的小方点：
  `post_along` 每 14 px、沿桥向宽度约 2 px；`post_across` 限定在低 wear 外侧半幅；压暗 0.34。
- 其余木板、颜色、路向、桥头收口、落影、布局、精灵、水面、岸带均不变。

渲染：`D:\\kudi-godot\\map-pilot05-p2z6-m8-harness`（p2z5 拷贝，仅 ROOT/截图前缀与 shader 桥面段变化）。
归档：6 张正式截图、总览/近景 sheet、p2z5/p2z6/demo 对照、两处 4× 局部放大、stats、harness 快照。
"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FONT_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
SRC = r"D:\kudi-godot\map-pilot05-p2z6-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z5-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z6-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z6-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z6-{k}.png"), os.path.join(OUT, f"m8-p2z6-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh)
    dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT)
        sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z6-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z6-overview-sheet.png",
      "p2z6 cross-river bridges (rail fade + outer post dots) — overview")
stack([os.path.join(OUT, f"m8-p2z6-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2z6-maxzoom-sheet.png", "p2z6 cross-river bridges — max zoom-in")

# ---- 三栏对照：p2z5 / p2z6 / demo ----
BOX = (620, 0, 1000, 210)
a_v = Image.open(os.path.join(OLD, "m8-p2z5-river-bank.png")).convert("RGB").crop(BOX)
b_v = Image.open(os.path.join(OUT, "m8-p2z6-river-bank.png")).convert("RGB").crop(BOX)
SC = 1.8
a_v = a_v.resize((int(a_v.width * SC), int(a_v.height * SC)), Image.LANCZOS)
b_v = b_v.resize((int(b_v.width * SC), int(b_v.height * SC)), Image.LANCZOS)
panels = [("p2z5 上一轮（栏杆在水线处截断、立柱为横向暗带）", a_v),
          ("p2z6 本轮（桥头淡入 + 外缘小方点）", b_v)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((700, 430, 900, 600)).resize(
        (b_v.height, b_v.height), Image.LANCZOS)
    panels.append(("demo 参考（河岸/过河结构）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet)
x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34))
    x += im.width + 10
sheet.save(os.path.join(OUT, "p2z6-vs-p2z5-bridge-compare.png"))

# ---- 两处关键桥位 4x 局部对照（p2z5 左 / p2z6 右）----
ZOOM_BOXES = [
    ("river-upper", "river-bank", (690, 15, 910, 210)),
    ("village-bridge", "village", (745, 330, 1020, 565)),
]
z = 4
zoom_panels = []
for tag, view, box in ZOOM_BOXES:
    a = Image.open(os.path.join(OLD, f"m8-p2z5-{view}.png")).convert("RGB").crop(box)
    b = Image.open(os.path.join(OUT, f"m8-p2z6-{view}.png")).convert("RGB").crop(box)
    a = a.resize((a.width * z, a.height * z), Image.Resampling.NEAREST)
    b = b.resize((b.width * z, b.height * z), Image.Resampling.NEAREST)
    row = Image.new("RGB", (a.width + b.width + 24, a.height + 34), (18, 18, 18))
    rd = ImageDraw.Draw(row)
    rd.text((8, 8), f"{tag} / p2z5", fill=(235, 235, 235), font=FONT_SMALL)
    rd.text((a.width + 20, 8), f"{tag} / p2z6", fill=(235, 235, 235), font=FONT_SMALL)
    row.paste(a, (0, 30))
    row.paste(b, (a.width + 24, 30))
    zoom_panels.append(row)
zw = max(im.width for im in zoom_panels)
zh = sum(im.height + 12 for im in zoom_panels) + 34
zs = Image.new("RGB", (zw, zh), (18, 18, 18))
zd = ImageDraw.Draw(zs)
zd.text((8, 8), "p2z6 rail fade / outer post dots — nearest-neighbor 4x crops", fill=(240, 240, 240), font=FONT)
yy = 30
for im in zoom_panels:
    zs.paste(im, (0, yy))
    yy += im.height + 12
zs.save(os.path.join(OUT, "p2z6-bridge-detail-zoom.png"))

# ---- 像素差异 ----
def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z5-{k}.png"))
    b = arr(os.path.join(OUT, f"m8-p2z6-{k}.png"))
    d = luma(b) - luma(a)
    ad = np.abs(d)
    luma_check[k] = {
        "diff_mean": round(float(d.mean()), 5),
        "abs_mean": round(float(ad.mean()), 5),
        "diff_max_brighter": round(float(d.max()), 3),
        "diff_max_darker": round(float(d.min()), 3),
        "px_absdiff_gt_0.02": int((ad > 0.02).sum()),
        "px_absdiff_gt_0.05": int((ad > 0.05).sum()),
        "px_absdiff_gt_0.10": int((ad > 0.10).sum()),
        "px_absdiff_gt_0.02_frac": round(float((ad > 0.02).mean()), 5),
    }

stats = {
    "schema": "p2z6-m8-godot-stats-v1",
    "status": "CANDIDATE",
    "scope": "跨河桥/渡口占位探针 v4 p2z6：不改布局/贴图/阴影/水面/岸带/木板参数，仅修正 p2z5 栏杆端头与立柱形态——"
             "rail_fade=smoothstep(0.16,0.50,wsub) 同时缩放栏杆色带与立柱；立柱改为 post_along（14 px 周期、半宽约 2 px）"
             "× post_across（wear 0.28–0.48 的栏杆外半幅）的小方点，压暗 0.34。",
    "proposal": "仍为程序化木板桥占位（非专用桥素材）。栏杆淡入区间、立柱周期/尺寸/压暗均 PROPOSED，待真人美术定版；"
                "桥宽仍与路同宽；无独立栏杆几何、桥墩、桥台、台阶；渡口/踏石/支流小桥未区分。",
    "godot": "4.7.2-stable (official) mono win64",
    "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
    "viewport": "1024x576",
    "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
    "harness": "D:/kudi-godot/map-pilot05-p2z6-m8-harness (copy of p2z5-m8; ROOT/prefix + bridge shader only)",
    "harness_snapshot": "harness/godot-harness-p2z6-m8/",
    "placed": 1007,
    "texture_mem_bytes": 107657728,
    "draw_calls": {"map-fit": 1885, "out-2x": 530, "village": 121, "village-wide": 597,
                   "field-upper": 106, "river-bank": 220},
    "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.533, "village": 6.633, "village-wide": 6.700,
                     "field-upper": 6.733, "river-bank": 6.600},
    "shader_delta": {
        "rail_fade": "smoothstep(0.16,0.50,wsub); multiplies rail color mix and posts",
        "rail_color": "unchanged from p2z5: (0.60,0.52,0.40), railm*0.85*rail_fade",
        "post_along": "1-smoothstep(0.0,0.14,min(fract((along+7)/14),1-fract(...)))",
        "post_across": "smoothstep(0.28,0.34,wear)*(1-smoothstep(0.40,0.48,wear))",
        "post_darkening": "wood *= 1-0.34*post (post already includes rail_fade)",
        "unchanged": "theta/r=30/15deg quantization, plank 6px/hash/seam/wood colors, side face, abutment, water shadow",
    },
    "luma_check_vs_p2z5": luma_check,
    "open_items": "栏杆仍为 shader 色带而非独立几何；桥头淡入是 mask 软过渡，不是真实桥台/端柱；"
                  "路口/宽路面方向量化偶发不稳；所有过河点同为木桥，未区分渡口/踏石/小桥；"
                  "参数 PROPOSED 待真人美术审核；AI 精灵未过双审核/法务。",
}
with open(os.path.join(OUT, "p2z6-m8-godot-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))
sids = list(meta.keys())
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json",
           "shadow-overlap-atten.json", "water_detail.png", "water_detail-meta.json",
           "water_detail_preview.png"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    src_fn = os.path.join(SRC, "textures", fn)
    if os.path.exists(src_fn):
        shutil.copy2(src_fn, os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
for k in KEYS:
    print(k, json.dumps(luma_check[k], ensure_ascii=False))
