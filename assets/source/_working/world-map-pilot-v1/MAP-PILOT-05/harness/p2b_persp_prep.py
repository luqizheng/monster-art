# -*- coding: utf-8 -*-
"""P2b 第二批 3/4 鸟瞰精灵候选预处理：针叶 A/B、林团 C、灌木 E（MAP-PILOT-05, CANDIDATE）。

视角口径：标准 §6.3.1——偏离垂直约 31° 的 3/4 鸟瞰，树木南侧露短树干；灌木低伏不露干。
输入：M4-SPRITES/downloads/gen-*-3q-*.png（Seedream 透明底 1536²）
输出：M4-SPRITES/validation/l3-*-3q-*-master-512 / game-<crown>px / -warm
统计：validation/p2b-tree-persp-prep-stats.json；对照表 validation/p2b-tree-persp-compare-sheet.png
复用 m4_sprite_prep.py 的去空边 / 预乘 alpha 重采样 / 暖色校正流程。
"""
import hashlib
import json
import os

import numpy as np
from PIL import Image, ImageDraw

from m4_sprite_prep import premul_resize, trim_square, hsv_stats, MASTER, FILL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(ROOT, "M4-SPRITES", "downloads")
OUT = os.path.join(ROOT, "M4-SPRITES", "validation")

SPEC = [
    ("l3-tree-conifer-3q-a", "gen-tree-conifer-3q-a.png", 64, "3/4 针叶 A（深翠绿松/杉，南侧露树干）"),
    ("l3-tree-conifer-3q-b", "gen-tree-conifer-3q-b.png", 60, "3/4 针叶 B（偏黄绿云杉，南侧露树干）"),
    ("l3-forest-cluster-3q-c", "gen-forest-cluster-3q-c.png", 144, "3/4 林团 C（多树冠叠压，南侧露短树干）"),
    ("l3-bush-3q-e", "gen-bush-3q-e.png", 32, "3/4 灌木 E（低矮橄榄绿叶团，不露干）"),
]

stats = {"schema": "p2b-tree-persp-prep-stats-v1", "status": "CANDIDATE",
         "view": "3/4 bird's-eye, ~31° off vertical (standard §6.3.1); trees expose short trunk on south/bottom side; bush stemless",
         "note": "AI 生成候选；无 seed 记录；许可/商用口径待真人/法务复核；未登记 manifest",
         "sprites": []}
tiles = []
for name, src, crown, role in SPEC:
    p = os.path.join(DL, src)
    im = Image.open(p).convert("RGBA")
    raw = np.asarray(im)
    raw_sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
    sq, bbox = trim_square(raw)
    master = premul_resize(sq, MASTER)
    Image.fromarray(master, "RGBA").save(os.path.join(OUT, f"{name}-master-512.png"))
    gc = int(round(crown / FILL))
    game = premul_resize(sq, gc)
    game = np.round(game).astype(np.uint8)
    Image.fromarray(game, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px.png"))
    base_hsv = hsv_stats(master)
    warm = game.copy()
    wf = warm[..., :3].astype(np.float32) * np.array([1.10, 1.03, 0.86], dtype=np.float32)
    warm[..., :3] = np.clip(np.round(wf), 0, 255).astype(np.uint8)
    dark_lift = float(base_hsv["V_mean"]) < 0.34
    if dark_lift:
        gamma = 0.84
        w2 = warm[..., :3].astype(np.float32) / 255.0
        warm[..., :3] = np.clip(np.round((w2 ** gamma) * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(warm, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px-warm.png"))
    warm_hsv = hsv_stats(np.asarray(Image.fromarray(warm, "RGBA").resize((MASTER, MASTER), Image.NEAREST)))
    stats["sprites"].append({
        "id": name, "role": role, "source": src, "source_sha256": raw_sha,
        "source_size": [raw.shape[1], raw.shape[0]], "bbox_xyxy": list(bbox),
        "master": [MASTER, MASTER], "game_canvas_px": gc, "crown_px": crown,
        "hsv": base_hsv, "hsv_warm_variant": warm_hsv, "warm_grade": [1.10, 1.03, 0.86],
        "dark_lift_gamma": 0.84 if dark_lift else None,
        "alpha_frac_master": round(float((master[..., 3] < 10).mean()), 3),
    })
    tiles.append((name, crown, gc, warm))
    print(name, "crown", crown, "canvas", gc, base_hsv)

# 对照表：现有 top-down 俯视模板（warm） vs 新 3/4 鸟瞰（warm），草色底，2× NN
old = [
    ("l3-tree-conifer-a", 64, 70, np.asarray(Image.open(os.path.join(OUT, "l3-tree-conifer-a-game-64px-warm.png")).convert("RGBA"))),
    ("l3-tree-conifer-b", 60, 66, np.asarray(Image.open(os.path.join(OUT, "l3-tree-conifer-b-game-60px-warm.png")).convert("RGBA"))),
    ("l3-forest-cluster-c", 144, 157, np.asarray(Image.open(os.path.join(OUT, "l3-forest-cluster-c-game-144px-warm.png")).convert("RGBA"))),
    ("l3-bush-cluster-e", 32, 35, np.asarray(Image.open(os.path.join(OUT, "l3-bush-cluster-e-game-32px-warm.png")).convert("RGBA"))),
]
cell = 240; pad = 16
rows = [("现有 top-down 俯视模板", old), ("新 3/4 鸟瞰（南侧露树干/低伏灌木）", tiles)]
H = pad * 2 + len(rows) * (cell + 34)
W = pad + cell * 4 + pad * 3
sheet = Image.new("RGB", (W, H), (30, 30, 30))
dr = ImageDraw.Draw(sheet)
for r, (label, row) in enumerate(rows):
    y0 = pad + r * (cell + 34)
    dr.text((pad, y0), label, fill=(240, 240, 240))
    for i, (name, crown, gc, game) in enumerate(row):
        x0 = pad + i * (cell + pad)
        dr.rectangle([x0, y0 + 20, x0 + cell - 1, y0 + 20 + cell - 1], fill=(137, 150, 72))
        g = Image.fromarray(game, "RGBA")
        s2 = g.resize((min(gc * 2, cell - 8), min(gc * 2, cell - 8)), Image.NEAREST)
        sheet.paste(s2, (x0 + (cell - s2.width) // 2, y0 + 20 + (cell - s2.height) // 2), s2)
        dr.text((x0 + 4, y0 + 20 + cell + 4), f"{name} crown={crown}px", fill=(220, 220, 220))
sheet.save(os.path.join(OUT, "p2b-tree-persp-compare-sheet.png"))

with open(os.path.join(OUT, "p2b-tree-persp-prep-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("written", OUT)
