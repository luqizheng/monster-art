# -*- coding: utf-8 -*-
"""岸边装饰加密探针（p2z2，CANDIDATE / PROPOSED）：在 p2z 岸带之上加密芦苇成丛 + 加少量浅滩岸石/碎石。

接在 p2z（程序化湿泥→砂砾岸带）之后：岸的位置已读得出来，本轮补岸上的装饰物，让河岸有疏密节奏。
- 沿用 p2q 的可行岸带口径（water R [0.05, 0.30) 浅边环 + 紧邻外侧草地；grass_w>0.60；避开路网/农田/聚落/深水邻域）。
- 芦苇（复用现役 `l3-reed-cattail-a` / `l3-reed-bundle-a`，45% 香蒲 / 55% 芦苇丛）：改为**成丛**——每丛 2–4 株，
  丛内间距 5–12 世界 px，丛心之间 ≥ 34 px，丛心距既有精灵 ≥ 14 px；目标 60 丛（约 180 株），原 120 株保留不动。
- 岸石/浅滩碎石（复用 `l3-rock-scree-3q-b` 缩小）：scale 0.34–0.52，岸带内（允许 water R<0.36 的极浅水边），
  与任何既有/新增精灵 ≥ 16 px，岸石之间 ≥ 80 px；目标 24 个。
- 只生成布局 JSON，不改任何精灵贴图；新节点的阴影衰减系数缺省 1.0（重叠软上限只针对密林树类）。

输入：M8-FOREST/validation/forest-layout-p2r.json（= 现役 862 节点布局）
      M7-STITCH/validation/water-mask-2048x1152.png、stitch-onehot-2048x1152.png、harness textures/road_mask.png、field_mask.png
输出：M8-FOREST/validation/forest-layout-p2z2.json、forest-layout-p2z2-stats.json
"""
import json
import os
from collections import Counter

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")
HARNESS = r"D:\kudi-godot\map-pilot05-p2z-m8-harness"
TEX = os.path.join(HARNESS, "textures")

WORLD_W, WORLD_H = 4096.0, 2304.0
GW, GH = 512, 288
SEED = 20261232
THRESH = 0.20
FIELD_THRESH = 0.15
ROAD_MARGIN = 14.0
VILLAGE = {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0}

SHORE_LO, SHORE_HI = 0.05, 0.30
TARGET_CLUMPS = 60
TARGET_ROCKS = 24
ROCK_WATER_HI = 0.36
ROCK_MIN_GAP = 80.0

EXIST_R = {"l3-tree-broadleaf-3q-b": 20.0, "l3-tree-broadleaf-3q-c": 20.0,
           "l3-tree-conifer-3q-a": 18.0, "l3-tree-conifer-3q-b": 16.0,
           "l3-forest-cluster-3q-c": 36.0, "l3-bush-3q-d": 9.0, "l3-bush-3q-e": 9.0,
           "l3-rock-scree-3q-b": 14.0, "l3-reed-cattail-a": 9.0, "l3-reed-bundle-a": 8.0}


def main():
    rng = np.random.default_rng(SEED)

    def load(path, name=None):
        if name:
            im = Image.open(os.path.join(path, name)).convert("RGB").resize((GW, GH), Image.BOX)
        else:
            im = Image.open(path).convert("RGB").resize((GW, GH), Image.BOX)
        return np.asarray(im, dtype=np.float32) / 255.0

    wm_path = os.path.join(ROOT, "M7-STITCH", "validation", "water-mask-2048x1152.png")
    if os.path.exists(wm_path):
        water = load(wm_path)[..., 0]
    else:
        water = load(TEX, "water_mask.png")[..., 0]
    one = load(os.path.join(ROOT, "M7-STITCH", "validation", "stitch-onehot-2048x1152.png"))
    grass, soil, rock = one[..., 0], one[..., 1], one[..., 2]
    gsum = np.maximum(grass + soil + rock, 1e-4)
    grass_w = grass / gsum
    road = load(TEX, "road_mask.png")[..., 0]
    field = load(TEX, "field_mask.png")[..., 0]

    road_prot = road > 0.05
    road_band = road_prot.copy()
    rad = int(np.ceil(ROAD_MARGIN / 8.0))
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            road_band |= np.roll(np.roll(road_prot, dy, 0), dx, 1)

    shore_core = (water >= SHORE_LO) & (water < SHORE_HI)
    shore_ring = shore_core.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            shore_ring |= np.roll(np.roll(shore_core, dy, 0), dx, 1)
    land_band = (water < SHORE_LO) & shore_ring
    feasible_band = shore_ring | land_band

    def in_village(x, y):
        d = ((x - VILLAGE["cx"]) / VILLAGE["rx"]) ** 2 + ((y - VILLAGE["cy"]) / VILLAGE["ry"]) ** 2
        return d < 1.0

    def cell_ok(x, y, water_hi=SHORE_HI, grass_lo=0.60, deep_check=True):
        u = int(np.clip((x + WORLD_W / 2) / WORLD_W * GW, 0, GW - 1))
        v = int(np.clip((y + WORLD_H / 2) / WORLD_H * GH, 0, GH - 1))
        if grass_w[v, u] <= grass_lo:
            return False
        if field[v, u] > FIELD_THRESH or road[v, u] > THRESH or road_band[v, u]:
            return False
        if water[v, u] >= water_hi:
            return False
        if deep_check:
            vv, uu = slice(max(0, v - 1), min(GH, v + 2)), slice(max(0, u - 1), min(GW, u + 2))
            if (water[vv, uu] >= 0.42).any():
                return False
        if in_village(x, y):
            return False
        return True

    base = json.load(open(os.path.join(OUTDIR, "forest-layout-p2r.json"), encoding="utf-8"))
    placed = [dict(p) for p in base["sprites"]]

    # 空间哈希：既有精灵与新增节点
    CELL = 48.0
    cells = {}

    def cell_key(x, y):
        return int((x + WORLD_W / 2) // CELL), int((y + WORLD_H / 2) // CELL)

    def far_enough(x, y, r):
        cx, cy = cell_key(x, y)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py, pr in cells.get((cx + dx, cy + dy), []):
                    if (px - x) ** 2 + (py - y) ** 2 < (r + pr) ** 2:
                        return False
        return True

    def put(x, y, r):
        cells.setdefault(cell_key(x, y), []).append((x, y, r))

    for p in placed:
        put(p["x"], p["y"], EXIST_R.get(p["id"], 12.0))

    def tint_for(rng):
        v = float(rng.uniform(0.94, 1.06))
        return [round(v * float(rng.uniform(0.97, 1.03)), 3), round(v, 3), round(v * float(rng.uniform(0.94, 1.02)), 3)]

    ys, xs = np.where(feasible_band)
    wx = (xs + 0.5) / GW * WORLD_W - WORLD_W / 2 + rng.uniform(-3, 3, xs.size)
    wy = (ys + 0.5) / GH * WORLD_H - WORLD_H / 2 + rng.uniform(-3, 3, ys.size)

    # ---------- 1) 芦苇成丛 ----------
    added_reeds = []
    clumps = 0
    for i in rng.permutation(xs.size):
        if clumps >= TARGET_CLUMPS:
            break
        cx0, cy0 = float(wx[i]), float(wy[i])
        if not cell_ok(cx0, cy0):
            continue
        if not far_enough(cx0, cy0, 14.0):
            continue
        n = int(rng.integers(2, 5))
        a0 = float(rng.uniform(0, 2 * np.pi))
        clump = []
        for k in range(n):
            ang = a0 + (2 * np.pi * k / n) + float(rng.uniform(-0.5, 0.5))
            dist = float(rng.uniform(5.0, 12.0))
            x = cx0 + np.cos(ang) * dist
            y = cy0 + np.sin(ang) * dist
            if not cell_ok(x, y, grass_lo=0.55):
                continue
            if not far_enough(x, y, 5.0):
                continue
            clump.append((x, y))
        if not clump:
            continue
        for x, y in clump:
            sid = "l3-reed-cattail-a" if rng.random() < 0.45 else "l3-reed-bundle-a"
            s = float(rng.uniform(0.80, 1.08))
            put(x, y, 8.0)
            added_reeds.append({"id": sid, "x": round(float(x), 1), "y": round(float(y), 1),
                                "scale": round(s, 3), "rot": 0.0,
                                "flip": bool(rng.random() < 0.5), "tint": tint_for(rng), "layer": "shore"})
        put(cx0, cy0, 10.0)  # 丛心占位：让相邻丛心至少隔 14+10=24 px 以上
        clumps += 1

    # ---------- 2) 岸石/浅滩碎石 ----------
    added_rocks = []
    rock_pts = []
    for i in rng.permutation(xs.size):
        if len(added_rocks) >= TARGET_ROCKS:
            break
        x, y = float(wx[i]), float(wy[i])
        if not cell_ok(x, y, water_hi=ROCK_WATER_HI, grass_lo=0.50, deep_check=False):
            continue
        if not far_enough(x, y, 16.0):
            continue
        if any((x - rx) ** 2 + (y - ry) ** 2 < ROCK_MIN_GAP ** 2 for rx, ry in rock_pts):
            continue
        s = float(rng.uniform(0.34, 0.52))
        v = float(rng.uniform(0.94, 1.04))
        rock_pts.append((x, y))
        put(x, y, 12.0)
        added_rocks.append({"id": "l3-rock-scree-3q-b", "x": round(x, 1), "y": round(y, 1),
                            "scale": round(s, 3), "rot": 0.0,
                            "flip": bool(rng.random() < 0.5),
                            "tint": [round(v * float(rng.uniform(0.97, 1.03)), 3), round(v, 3),
                                     round(v * float(rng.uniform(0.94, 1.01)), 3)],
                            "layer": "shore_rock"})

    all_sprites = placed + added_reeds + added_rocks
    cnt = Counter(p["id"] for p in all_sprites)
    stats = {"schema": "m8-forest-layout-p2z2-stats-v1", "status": "CANDIDATE",
             "source_layout": "M8-FOREST/validation/forest-layout-p2r.json (862 nodes, 现役 p2z harness 同源)",
             "seed": SEED, "world": [int(WORLD_W), int(WORLD_H)],
             "before": len(placed), "after": len(all_sprites),
             "added_reeds": len(added_reeds), "reed_clumps": clumps,
             "added_rocks": len(added_rocks),
             "counts_by_id": dict(cnt),
             "params": {"shore_water_R": [SHORE_LO, SHORE_HI], "rock_water_R_hi": ROCK_WATER_HI,
                        "grass_weight_min": 0.60, "reed_clump_size": [2, 4], "reed_clump_inner_dist": [5, 12],
                        "reed_clump_center_gap": 34.0, "clump_to_existing_min": 14.0,
                        "reed_scale": [0.80, 1.08], "cattail_ratio": 0.45,
                        "rock_scale": [0.34, 0.52], "rock_gap": ROCK_MIN_GAP, "rock_to_existing_min": 16.0,
                        "deep_water_neighbor_block": "3×3 内 R>=0.42 不落（岸石不做此检查）"},
             "note": "在 p2r 862 节点之后追加 180 左右成丛芦苇 + 24 个缩小版岸石（layer=shore / shore_rock）；不改既有节点与贴图。",
             "open_items": "芦苇/香蒲精灵本身为 AI 候选，未过真人双审核/法务；密度、丛大小、岸石数量与尺度为探针初值 PROPOSED 待真人美术定版；岸石复用碎石堆精灵缩小，非专用岸石素材；跨河桥/渡口仍为占位。"}
    json.dump({"schema": "m8-forest-layout-p2z2-v1", "seed": SEED, "world": [int(WORLD_W), int(WORLD_H)],
               "note": "p2z2 shore decoration densify on p2r layout: clustered reeds + small shore rocks; CANDIDATE/PROPOSED.",
               "sprites": all_sprites},
              open(os.path.join(OUTDIR, "forest-layout-p2z2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(stats, open(os.path.join(OUTDIR, "forest-layout-p2z2-stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps({k: stats[k] for k in ["before", "after", "added_reeds", "reed_clumps", "added_rocks", "counts_by_id"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()