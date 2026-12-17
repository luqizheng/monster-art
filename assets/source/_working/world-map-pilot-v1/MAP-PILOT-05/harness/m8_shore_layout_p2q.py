# -*- coding: utf-8 -*-
"""岸线过渡植被探针（MAP-PILOT-05，p2q，CANDIDATE / PROPOSED）。

在 water mask 贴岸浅边及紧邻草地采样矮丛/芦苇占位，沿河岸与池塘边缘成带分布；
复用现役矮灌木精灵（bush-3q-d/e）做占位形态——专用芦苇/香蒲精灵后续接素材流程。

口径（PROPOSED 临时探针）：
  - 岸带 = water R 覆盖 [0.05, 0.30) 的浅边环，以及其外侧紧邻 1–2 栅格的草地；
  - 避开深水（R≥0.30，且 3×3 邻域 R≥0.42 视为贴深水）、避开既有 p2p 精灵的最小间距；
  - 草地权重 grass_w>0.60 才落（允许贴近裸土岸坡边缘，比林带 0.82 松）；
  - 最小间距 18 世界 px（矮丛比乔木密）；密度按岸带长度抽稀，目标数量为上限；
  - 不压路网/农田/聚落环（沿用 p2o 避让口径）。

输入：M8-FOREST/validation/forest-layout-p2p.json（现役布局）
输出：M8-FOREST/validation/forest-layout-p2q.json（p2p + 岸线植被）
      M8-FOREST/validation/forest-layout-p2q-stats.json（对照统计）
"""
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")
DEPLOY = r"D:\kudi-godot\map-pilot05-p2p-m8-harness"
TEX = os.path.join(DEPLOY, "textures")

WORLD_W, WORLD_H = 4096.0, 2304.0
GW, GH = 512, 288
SEED = 20261231
THRESH = 0.20
FIELD_THRESH = 0.15
ROAD_MARGIN = 14.0
VILLAGE = {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0}

SHORE_LO, SHORE_HI = 0.05, 0.30
MIN_SHORE = 18.0
TARGET_SHORE = 120


def main():
    rng = np.random.default_rng(SEED)

    def load(name):
        im = Image.open(os.path.join(TEX, name)).convert("RGB").resize((GW, GH), Image.BOX)
        return np.asarray(im, dtype=np.float32) / 255.0

    one = np.asarray(Image.open(os.path.join(ROOT, "M7-STITCH", "validation",
                                              "stitch-onehot-2048x1152.png")).convert("RGB")
                     .resize((GW, GH), Image.BOX), dtype=np.float32) / 255.0
    grass, soil, rock = one[..., 0], one[..., 1], one[..., 2]
    gsum = np.maximum(grass + soil + rock, 1e-4)
    grass_w = grass / gsum

    water = load("water_mask.png")[..., 0]
    road = load("road_mask.png")[..., 0]
    field = load("field_mask.png")[..., 0]

    # 路肩膨胀
    road_prot = road > 0.05
    road_band = road_prot.copy()
    rad = int(np.ceil(ROAD_MARGIN / 8.0))
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            road_band |= np.roll(np.roll(road_prot, dy, 0), dx, 1)

    # 岸带：浅边环 + 外侧紧邻草地（浅边做 1 格膨胀）
    shore_core = (water >= SHORE_LO) & (water < SHORE_HI)
    shore_ring = shore_core.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            shore_ring |= np.roll(np.roll(shore_core, dy, 0), dx, 1)
    # 外侧紧邻：水 R<0.05 但邻接浅边
    land_band = (water < SHORE_LO) & shore_ring
    feasible_band = shore_ring | land_band

    def in_village(x, y):
        d = ((x - VILLAGE["cx"]) / VILLAGE["rx"]) ** 2 + ((y - VILLAGE["cy"]) / VILLAGE["ry"]) ** 2
        return d < 1.0

    base = json.load(open(os.path.join(OUTDIR, "forest-layout-p2p.json"), encoding="utf-8"))
    placed = [dict(p) for p in base["sprites"]]

    # 既有精灵登记进间距哈希
    cells = {}
    def far_enough(x, y, r):
        cx, cy = int((x + WORLD_W / 2) // 48), int((y + WORLD_H / 2) // 48)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py, pr in cells.get((cx + dx, cy + dy), []):
                    if (px - x) ** 2 + (py - y) ** 2 < (r + pr) ** 2:
                        return False
        return True

    def put(x, y, r):
        cx, cy = int((x + WORLD_W / 2) // 48), int((y + WORLD_H / 2) // 48)
        cells.setdefault((cx, cy), []).append((x, y, r))

    for p in placed:
        put(p["x"], p["y"], MIN_SHORE)

    # 候选点：在岸带栅格内按世界坐标均匀撒点
    ys, xs = np.where(feasible_band)
    if xs.size == 0:
        raise SystemExit("no shore band found")
    # 栅格 → 世界坐标（格中心）
    wx = (xs + 0.5) / GW * WORLD_W - WORLD_W / 2
    wy = (ys + 0.5) / GH * WORLD_H - WORLD_H / 2
    # 每格内再抖动半格
    wx += rng.uniform(-4, 4, xs.size)
    wy += rng.uniform(-4, 4, xs.size)

    def grid_ok(i):
        u, v = int(xs[i]), int(ys[i])
        if grass_w[v, u] <= 0.60:
            return False
        if field[v, u] > FIELD_THRESH or road[v, u] > THRESH or road_band[v, u]:
            return False
        if water[v, u] >= SHORE_HI or water[v, u] < 0.0:
            return False
        # 邻域查深水：若任一字格 R>=0.42 则视为贴深水，不放在岸边
        vv, uu = slice(max(0, v - 1), min(GH, v + 2)), slice(max(0, u - 1), min(GW, u + 2))
        if (water[vv, uu] >= 0.42).any():
            return False
        if in_village(wx[i], wy[i]):
            return False
        return True

    order = rng.permutation(xs.size)
    added = []
    for i in order:
        if len(added) >= TARGET_SHORE:
            break
        if not grid_ok(i):
            continue
        x, y = float(wx[i]), float(wy[i])
        if not far_enough(x, y, MIN_SHORE):
            continue
        put(x, y, MIN_SHORE)
        s = float(rng.uniform(0.85, 1.05))
        v = float(rng.uniform(0.94, 1.06))
        tint = [round(v * float(rng.uniform(0.97, 1.03)), 3), round(v, 3),
                round(v * float(rng.uniform(0.94, 1.02)), 3)]
        sid = "l3-bush-3q-d" if rng.random() < 0.45 else "l3-bush-3q-e"
        added.append({"id": sid, "x": round(x, 1), "y": round(y, 1), "scale": round(s, 3),
                      "rot": 0.0, "flip": bool(rng.random() < 0.5), "tint": tint,
                      "layer": "shore"})

    all_sprites = placed + added
    from collections import Counter
    cnt = Counter(p["id"] for p in all_sprites)
    stats = {"schema": "m8-forest-layout-p2q-stats-v1", "status": "CANDIDATE",
             "source_layout": "M8-FOREST/validation/forest-layout-p2p.json",
             "seed": SEED, "world": [int(WORLD_W), int(WORLD_H)],
             "before_p2p": len(placed), "after_p2q": len(all_sprites),
             "added_shore": len(added),
             "counts_by_id": dict(cnt),
             "shore_params": {"shore_water_R": [SHORE_LO, SHORE_HI], "min_spacing_world_px": MIN_SHORE,
                              "target": TARGET_SHORE, "grass_weight_min": 0.60,
                              "note": "shore vegetation reuses bush 3q-d/e as placeholder; dedicated reed/cattail sprites are a later asset task"},
             "open_items": "芦苇/香蒲专用精灵未出，当前为矮丛占位；岸线植被种类/密度/色板/高低层次待真人美术定版；是否在岸坡保留裸土滩地由美术与模拟层决定。"}
    json.dump({"schema": "m8-forest-layout-p2q-v1", "seed": SEED,
               "world": [int(WORLD_W), int(WORLD_H)],
               "note": "p2q shore vegetation added along water edge; bush placeholders; CANDIDATE/PROPOSED.",
               "sprites": all_sprites},
              open(os.path.join(OUTDIR, "forest-layout-p2q.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(stats, open(os.path.join(OUTDIR, "forest-layout-p2q-stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
