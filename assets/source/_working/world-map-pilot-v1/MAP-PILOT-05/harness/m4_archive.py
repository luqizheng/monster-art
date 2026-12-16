# -*- coding: utf-8 -*-
"""M4 归档脚本：重排精灵对照表（暖色变体）、生成引擎总览表、汇总 stats 到 validation/godot/m4-sprites/。"""
import json
import os
import shutil

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAL = os.path.join(ROOT, "M4-SPRITES", "validation")
SHOTS = r"D:\kudi-godot\map-pilot05-m4-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "m4-sprites")
os.makedirs(OUT, exist_ok=True)

ITEMS = [
    ("l3-tree-broadleaf-a", 56, "A broadleaf 56"),
    ("l3-tree-broadleaf-b", 56, "B broadleaf 56"),
    ("l3-forest-cluster-c", 132, "C cluster 132"),
    ("l3-bush-cluster-d", 34, "D bush 34"),
]
BG = (137, 150, 72)

# 1) 精灵对照表：暖色变体（正式送入 harness 的版本），每个 cell 240，游戏尺寸 2x 最近邻
cell, pad, cap = 240, 14, 26
W = cell * len(ITEMS) + pad * (len(ITEMS) + 1)
H = cell + cap + pad * 2
sheet = Image.new("RGB", (W, H), (28, 28, 28))
dr = ImageDraw.Draw(sheet)
for i, (name, crown, label) in enumerate(ITEMS):
    f = os.path.join(VAL, f"{name}-game-{crown}px-warm.png")
    g = Image.open(f).convert("RGBA")
    x0 = pad + i * (cell + pad)
    dr.rectangle([x0, pad, x0 + cell - 1, pad + cell - 1], fill=BG)
    s2 = g.resize((min(g.width * 2, cell - 8), min(g.height * 2, cell - 8)), Image.NEAREST)
    sheet.paste(s2, (x0 + (cell - s2.width) // 2, pad + (cell - s2.height) // 2), s2)
    dr.text((x0 + 6, pad + cell + 6), label + "  (warm, 2x NN)", fill=(232, 232, 232))
sheet.save(os.path.join(VAL, "m4-sprites-sheet.png"))
shutil.copyfile(os.path.join(VAL, "m4-sprites-sheet.png"), os.path.join(OUT, "m4-sprites-sheet.png"))

# 2) 引擎截图归档
for k in ["m4-map-fit", "m4-out-2x", "m4-maxzoom-grass", "m4-maxzoom-soil-boundary"]:
    shutil.copyfile(os.path.join(SHOTS, k + ".png"), os.path.join(OUT, k + ".png"))

# 3) 总览表：max zoom-in 两图上下拼接
a = Image.open(os.path.join(SHOTS, "m4-maxzoom-grass.png")).convert("RGB")
b = Image.open(os.path.join(SHOTS, "m4-maxzoom-soil-boundary.png")).convert("RGB")
ov = Image.new("RGB", (a.width, a.height + b.height + 30), (24, 24, 24))
ov.paste(a, (0, 0)); ov.paste(b, (0, a.height + 30))
d2 = ImageDraw.Draw(ov)
d2.text((12, a.height + 7), "L3 trees on M7  |  TOP: m4-maxzoom-grass (zoom 1.0)   BOTTOM: m4-maxzoom-soil-boundary (zoom 1.0)", fill=(235, 235, 235))
ov.save(os.path.join(OUT, "m4-sprites-overview-sheet.png"))

# 4) 引擎统计（像素统计 + 运行记录）
import numpy as np


def stat(p):
    arr = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0
    l = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    return round(float(l.mean()), 4), round(float(l.std()), 4)


stats = {
    "schema": "m4-sprites-godot-stats-v1", "status": "CANDIDATE",
    "engine": "Godot 4.7.2-stable / Forward Plus / RTX 4060 Laptop / 1024x576 window",
    "harness": "D:/kudi-godot/map-pilot05-m4-harness (snapshot harness/godot-harness-m4)",
    "sprites": {"tree": "A/B broadleaf crown 56 px", "cluster": "C cluster crown 132 px", "bush": "D bush crown 34 px", "texture": "warm variant (±2% modulate jitter, rotation 0..360, scale 0.92..1.10, engine-side drop shadow offset (4,6) alpha 0.32)"},
    "placement": "seed 20261221; PROPOSED placeholder: grove @(-160,-70) radii(235,130) tree 26 / cluster 6 @(200,110) / bush 12; boundary grove @(-90,190) radii(120,60) tree 5 / bush 3; total 52 nodes (each node = shadow + body sprite)",
    "shots": {
        "m4-map-fit.png": {"zoom": 0.25, "center": [0, 0], "luma_mean_sd": stat(os.path.join(SHOTS, "m4-map-fit.png"))},
        "m4-out-2x.png": {"zoom": 0.5, "center": [0, 0], "luma_mean_sd": stat(os.path.join(SHOTS, "m4-out-2x.png"))},
        "m4-maxzoom-grass.png": {"zoom": 1.0, "center": [-72, 21], "luma_mean_sd": stat(os.path.join(SHOTS, "m4-maxzoom-grass.png"))},
        "m4-maxzoom-soil-boundary.png": {"zoom": 1.0, "center": [-122, 214], "luma_mean_sd": stat(os.path.join(SHOTS, "m4-maxzoom-soil-boundary.png"))},
    },
    "perf": {"draw_calls": [53, 53, 53, 36], "tex_mem_bytes": 56732672, "avg_frame_ms": [8.067, 6.767, 6.633, 6.467],
             "note": "draw call = 1 地形 rect + 每精灵 2（投影+本体）；M7 基线 draw call 1 / 54,493,184 B / 6.5-6.7 ms"},
    "observations": [
        "比例：zoom 1.0 下树冠 56 px ≈ 屏宽 5.5%，与 §6.3.1 参考 44-60 px 一致；林团 132 px ≈ 屏宽 12.9%；灌木 34 px。",
        "首次裸色变体偏蓝青，与草地黄绿口径冲突；暖色校正 [1.10,1.03,0.86] 后融合度明显改善（采用暖色变体进 harness）。",
        "稀疏单点式散布读作零散灌木；改为 6 个林团互相叠压 + 26 树 + 12 灌木后，林带在 zoom 0.25/0.5/1.0 三档均读作连片林地。",
        "引擎侧统一投影（光左上→影右下，不烘焙）显著增强树冠立体感与可读性。",
        "与 demo 差距：缺更大面积连续森林带、水系/岸线（L4）、道路/聚落（L5）、田块（麦田）；草地当前偏黄且高频噪点较强。",
    ],
}
with open(os.path.join(OUT, "m4-sprites-godot-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("archived to", OUT, json.dumps(stats["shots"], ensure_ascii=False))