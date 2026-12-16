# -*- coding: utf-8 -*-
"""M8 归档：精灵 10 模板对照表、引擎截图与总览表、stats json。"""
import hashlib
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAL = os.path.join(ROOT, "M4-SPRITES", "validation")
M8 = os.path.join(ROOT, "M8-FOREST", "validation")
SHOTS = r"D:\kudi-godot\map-pilot05-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "m8-forest")
os.makedirs(OUT, exist_ok=True)

# v0.2.1（2026-12-16）：树冠游戏尺寸放大到 60–68 px；v0.1 旧尺寸文件已移除。
# 注意：本脚本输出目录为 v0.1 的 validation/godot/m8-forest/（历史证据）；P1 重跑归档见 harness/p1_grass_archive.py。
ITEMS = [
    ("l3-tree-broadleaf-a", 64, "A broadleaf 64"), ("l3-tree-broadleaf-b", 64, "B broadleaf 64"),
    ("l3-tree-broadleaf-c", 68, "C broadleaf 68"), ("l3-tree-broadleaf-d", 66, "D broadleaf 66"),
    ("l3-tree-conifer-a", 64, "Conifer A 64"), ("l3-tree-conifer-b", 60, "Conifer B 60"),
    ("l3-forest-cluster-c", 144, "Cluster C 144"), ("l3-bush-cluster-d", 36, "Bush D 36"),
    ("l3-bush-cluster-e", 32, "Bush E 32"), ("l3-rock-pile-f", 50, "Rock pile F 50"),
]
BG = (137, 150, 72)
cell, pad, cap = 220, 12, 22
cols = 5
rows = (len(ITEMS) + cols - 1) // cols
W = cell * cols + pad * (cols + 1)
H = rows * (cell + cap) + pad * 2
sheet = Image.new("RGB", (W, H), (28, 28, 28))
dr = ImageDraw.Draw(sheet)
for i, (name, crown, label) in enumerate(ITEMS):
    raw = os.path.join(VAL, f"{name}-game-{crown}px.png")
    warm = os.path.join(VAL, f"{name}-game-{crown}px-warm.png")
    f = raw if name == "l3-rock-pile-f" else warm
    g = Image.open(f).convert("RGBA")
    x0 = pad + (i % cols) * (cell + pad)
    y0 = pad + (i // cols) * (cell + cap)
    dr.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=BG)
    k = min((cell - 8) / g.width, (cell - 8) / g.height)
    s2 = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS if k < 1.2 else Image.NEAREST)
    sheet.paste(s2, (x0 + (cell - s2.width) // 2, y0 + (cell - s2.height) // 2), s2)
    dr.text((x0 + 6, y0 + cell + 4), label + (" (raw)" if name == "l3-rock-pile-f" else " (warm)"), fill=(232, 232, 232))
sheet.save(os.path.join(VAL, "m4-sprites-sheet-10.png"))
shutil.copyfile(os.path.join(VAL, "m4-sprites-sheet-10.png"), os.path.join(OUT, "m8-sprites-sheet-10.png"))

KEYS = ["m8-map-fit", "m8-out-2x", "m8-maxzoom-grass", "m8-maxzoom-soil-boundary", "m8-maxzoom-rock-boundary"]
for k in KEYS:
    shutil.copyfile(os.path.join(SHOTS, k + ".png"), os.path.join(OUT, k + ".png"))


def stack(keys, labels, name):
    ims = [Image.open(os.path.join(SHOTS, k + ".png")).convert("RGB") for k in keys]
    bar = 26
    H2 = sum(im.height + bar for im in ims)
    ov = Image.new("RGB", (ims[0].width, H2), (22, 22, 22))
    d = ImageDraw.Draw(ov)
    y = 0
    for im, lb in zip(ims, labels):
        d.text((12, y + 6), lb, fill=(236, 236, 236))
        ov.paste(im, (0, y + bar))
        y += im.height + bar
    ov.save(os.path.join(OUT, name))


stack(["m8-map-fit", "m8-out-2x"], ["m8-map-fit  zoom 0.25  (whole world 4096x2304 fitted, 770 sprites)",
                                    "m8-out-2x  zoom 0.50  (roughly half of the demo reference framing)"], "m8-overview-sheet.png")
stack(["m8-maxzoom-grass", "m8-maxzoom-soil-boundary", "m8-maxzoom-rock-boundary"],
      ["m8-maxzoom-grass  zoom 1.0 (max zoom-in, grass forest tract)",
       "m8-maxzoom-soil-boundary  zoom 1.0 (grass-soil edge + forest)",
       "m8-maxzoom-rock-boundary  zoom 1.0 (grass-rock edge + rock piles)"], "m8-maxzoom-sheet.png")


def stat(p):
    arr = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0
    l = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    return round(float(l.mean()), 4), round(float(l.std()), 4)


lay = json.load(open(os.path.join(M8, "forest-layout.json"), encoding="utf-8"))
lstats = json.load(open(os.path.join(M8, "forest-layout-stats.json"), encoding="utf-8"))
stats = {
    "schema": "m8-forest-godot-stats-v1", "status": "CANDIDATE",
    "engine": "Godot 4.7.2-stable / Forward Plus / RTX 4060 Laptop / 1024x576 window",
    "harness": "D:/kudi-godot/map-pilot05-m8-harness (snapshot harness/godot-harness-m8)",
    "layout": {"file": "M8-FOREST/validation/forest-layout.json", "sha256": hashlib.sha256(open(os.path.join(M8, "forest-layout.json"), "rb").read()).hexdigest(),
               "sprites": len(lay["sprites"]), "seed": lay["seed"], "counts_by_id": lstats["counts_by_id"],
               "conifer_share_of_trees": lstats["conifer_share_of_trees"], "tree_and_cluster_area_share": lstats["tree_and_cluster_area_share"],
               "density_thresholds": lstats["density_thresholds"]},
    "render": {"draw_calls_visible_per_shot": {"m8-map-fit": 660, "m8-out-2x": 174, "m8-maxzoom-grass": 61, "m8-maxzoom-soil-boundary": 45, "m8-maxzoom-rock-boundary": 24},
               "tex_mem_bytes": 54953984, "avg_frame_ms": {"m8-map-fit": 8.067, "m8-out-2x": 6.6, "m8-maxzoom-grass": 6.567, "m8-maxzoom-soil-boundary": 6.533, "m8-maxzoom-rock-boundary": 6.533},
               "note": "visible draw call = 1 terrain rect + 2 per visible sprite (shadow + body); no atlas/batching yet"},
    "shots": {k + ".png": {"luma_mean_sd": stat(os.path.join(SHOTS, k + ".png"))} for k in KEYS},
    "observations": [
        "分布层把森林集中为几条林带/林地（草地内密度场高分位处），与裸岩/裸土自然让开；草地上其余区域留白，整图 zoom 0.25 已可读作'有地形结构的世界地图'。",
        "针叶树第一版过深过蓝（H≈105, V≈0.31），在草地上读作'黑海胆/黑星'；加暖色校正 + gamma 0.84 提亮暗部（V→0.38, H→86-90）并把针叶占比从 0.57 降到 0.41 后，读作松林；仍比草地深一档，属正常明度对比。",
        "树木间距 24 + 林团 52 个叠压后，核心林带在 zoom 0.5/1.0 读作连片林地；但树量受最小间距与候选池限制（目标 660 实得 546），高密度核心仍偏'疏林/公园'而非密林，若要更密需提高候选池或加林冠底层贴片。",
        "岩石堆约束较严（草地紧邻裸岩带 + 密度场），只落成 7 个；裸岩区内部未铺散石，岩区边缘略显空。",
        "对 demo 的剩余差距：无水系/岸线（L4）、无道路/聚落/农田（L5）、森林边界无林下过渡（草地直接接树冠）、草甸高频噪点偏强。",
    ],
}
with open(os.path.join(OUT, "m8-forest-godot-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("archived", OUT, len(KEYS), "shots")