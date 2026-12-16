# -*- coding: utf-8 -*-
"""P2c 第三批 3/4 精灵：灌木 D（果点）、岩石堆 F（MAP-PILOT-05, CANDIDATE）。

灌木 D 走暖色校正 + 暗部提亮；岩石堆 F 保持 raw（不做暖色校正，沿用 M4 岩石口径）。
输入：M4-SPRITES/downloads/gen-*-3q-*.png（Seedream 透明底 1536²）
统计：validation/p2c-tree-persp-prep-stats.json；对照表 validation/p2c-tree-persp-compare-sheet.png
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

# name, 源文件, crown, 角色, 是否 raw（raw 不做暖色校正）
SPEC = [
    ("l3-bush-3q-d", "gen-bush-3q-d.png", 36, "3/4 灌木 D（橄榄绿叶团 + 橙黄果点）", False),
    ("l3-rock-pile-3q-f", "gen-rock-pile-3q-f.png", 50, "3/4 岩石堆 F（暖灰褐磐石小堆，苔斑）", True),
]

stats = {"schema": "p2c-tree-persp-prep-stats-v1", "status": "CANDIDATE",
         "view": "3/4 bird's-eye, ~31° off vertical (standard §6.3.1)",
         "note": "AI 生成候选；无 seed 记录；许可/商用口径待真人/法务复核；未登记 manifest",
         "sprites": []}
tiles = []
for name, src, crown, role, raw in SPEC:
    p = os.path.join(DL, src)
    im = Image.open(p).convert("RGBA")
    raw_arr = np.asarray(im)
    raw_sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
    sq, bbox = trim_square(raw_arr)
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
    dark_lift = (not raw) and float(base_hsv["V_mean"]) < 0.34
    if dark_lift:
        gamma = 0.84
        w2 = warm[..., :3].astype(np.float32) / 255.0
        warm[..., :3] = np.clip(np.round((w2 ** gamma) * 255.0), 0, 255).astype(np.uint8)
    Image.fromarray(warm, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px-warm.png"))
    warm_hsv = hsv_stats(np.asarray(Image.fromarray(warm, "RGBA").resize((MASTER, MASTER), Image.NEAREST)))
    stats["sprites"].append({
        "id": name, "role": role, "source": src, "source_sha256": raw_sha,
        "source_size": [raw_arr.shape[1], raw_arr.shape[0]], "bbox_xyxy": list(bbox),
        "master": [MASTER, MASTER], "game_canvas_px": gc, "crown_px": crown,
        "variant": "raw" if raw else "warm",
        "hsv": base_hsv, "hsv_warm_variant": warm_hsv, "warm_grade": None if raw else [1.10, 1.03, 0.86],
        "dark_lift_gamma": 0.84 if dark_lift else None,
        "alpha_frac_master": round(float((master[..., 3] < 10).mean()), 3),
    })
    tiles.append((name, crown, gc, game if raw else warm))
    print(name, "crown", crown, "canvas", gc, "raw" if raw else "warm", base_hsv)

# 对照表：现有 top-down D/F（D warm / F raw） vs 新 3/4
old = [
    ("l3-bush-cluster-d", 36, 39, np.asarray(Image.open(os.path.join(OUT, "l3-bush-cluster-d-game-36px-warm.png")).convert("RGBA"))),
    ("l3-rock-pile-f", 50, 54, np.asarray(Image.open(os.path.join(OUT, "l3-rock-pile-f-game-50px.png")).convert("RGBA"))),
]
cell = 240; pad = 16
rows = [("现有 top-down 俯视", old), ("新 3/4 鸟瞰", tiles)]
H = pad * 2 + len(rows) * (cell + 34)
W = pad + cell * 2 + pad * 2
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
sheet.save(os.path.join(OUT, "p2c-tree-persp-compare-sheet.png"))

with open(os.path.join(OUT, "p2c-tree-persp-prep-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("written", OUT)
