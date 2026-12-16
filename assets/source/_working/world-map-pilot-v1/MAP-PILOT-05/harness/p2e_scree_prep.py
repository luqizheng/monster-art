# -*- coding: utf-8 -*-
"""P2e 碎石堆细碎化重做（MAP-PILOT-05, CANDIDATE）。

用户反馈：31° 鸟瞰下旧磐石堆有与树差不多大的石头，且岩石投影读作贴图；
新候选改为零碎小碎石/砾石，不出现巨石磐石。raw 口径（沿用 M4 岩石，不做暖色校正）。
输入：M4-SPRITES/downloads/gen-rock-scree-3q-*.png（Seedream 透明底 1536²）
统计：validation/p2e-rock-scree-prep-stats.json；对照表 p2e-rock-scree-compare-sheet.png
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

# name, 源文件, crown, 角色
SPEC = [
    ("l3-rock-scree-3q-a", "gen-rock-scree-3q-a.png", 50, "3/4 暖灰褐圆钝小碎石+细砾"),
    ("l3-rock-scree-3q-b", "gen-rock-scree-3q-b.png", 50, "3/4 中性冷灰多角碎石+细砾"),
]

stats = {"schema": "p2e-rock-scree-prep-stats-v1", "status": "CANDIDATE",
         "view": "3/4 bird's-eye, ~31° off vertical (standard §6.3.1)",
         "note": "AI 生成候选；无 seed 记录；许可/商用口径待真人/法务复核；未登记 manifest；"
                 "取代旧 l3-rock-pile-3q-f（磐石版），旧版保留不删",
         "sprites": []}
tiles = []
for name, src, crown, role in SPEC:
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
    stats["sprites"].append({
        "id": name, "role": role, "source": src, "source_sha256": raw_sha,
        "source_size": [raw_arr.shape[1], raw_arr.shape[0]], "bbox_xyxy": list(bbox),
        "master": [MASTER, MASTER], "game_canvas_px": gc, "crown_px": crown,
        "variant": "raw", "hsv": base_hsv,
        "alpha_frac_master": round(float((master[..., 3] < 10).mean()), 3),
    })
    tiles.append((name, crown, gc, game))
    print(name, "crown", crown, "canvas", gc, base_hsv)

# 对照表：旧磐石 3q-f vs 新碎石 a/b
old = [("l3-rock-pile-3q-f", 50, 54,
        np.asarray(Image.open(os.path.join(OUT, "l3-rock-pile-3q-f-game-50px.png")).convert("RGBA")))]
cell = 240; pad = 16
rows = [("旧磐石堆（待替换）", old), ("新 3/4 碎石候选", tiles)]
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
sheet.save(os.path.join(OUT, "p2e-rock-scree-compare-sheet.png"))

with open(os.path.join(OUT, "p2e-rock-scree-prep-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("written", OUT)
