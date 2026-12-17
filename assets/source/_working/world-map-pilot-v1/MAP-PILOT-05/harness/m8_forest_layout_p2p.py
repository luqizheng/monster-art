# -*- coding: utf-8 -*-
"""M8 分布层可行域内补密（MAP-PILOT-05，探针 p2p，CANDIDATE / PROPOSED）。

背景：p2o 避让后 770→622，林带局部偏疏。本脚本在 p2o 避让可行域内（草地基底 +
避开水面/路网路肩/农田/聚落环），按 fBm 密度场加权补抽乔木/灌木，恢复林带饱满度；
碎石不补发（数量本就受岩-草邻接约束，留待后续裸岩区散石层）。

口径（PROPOSED 临时探针）：
  - 可行域判定沿用 p2o：water/field 覆盖 >0.20 禁入；road 覆盖 >0.20 禁入 + 路肩膨胀带；
    聚落椭圆环内仅灌木可入；
  - 草地权重 grass_w > 0.82 才允许（与 M8 原分布层一致）；
  - 密度场 D = fBm(8:5:.45, 16:9:.30, 32:18:.15, 64:36:.10)，1–99 分位归一；
    补抽权重随 D 上升，核心带权重更高；
  - 最小间距沿用现役：乔木/林团 24、灌木 32；空间哈希 48 px 格；
  - 模板沿用现役 3q 集合：阔叶 3q-b/c、针叶 3q-a/b、林团 3q-c、灌木 3q-d/e；
    针叶/阔叶由 conifer_score 决定（口径同 M8），scale/rot/flip/tint 确定性生成。
  - 补抽数量为目标值，间距打满后抽取失败即停止，不强行凑数。

输入：M8-FOREST/validation/forest-layout-p2o.json（避让后现役布局）
输出：M8-FOREST/validation/forest-layout-p2p.json（补密后）
      M8-FOREST/validation/forest-layout-p2p-stats.json（p2o→p2p 对照）
"""
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")
DEPLOY = r"D:\kudi-godot\map-pilot05-p2o-m8-harness"
TEX = os.path.join(DEPLOY, "textures")

WORLD_W, WORLD_H = 4096.0, 2304.0
GW, GH = 512, 288
SEED = 20261230
THRESH = 0.20
FIELD_THRESH = 0.15   # 农田软边留余量，避免灌木/树骑到田埂过渡带
EDGE_LO = 0.05
ROAD_MARGIN = 14.0
VILLAGE = {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0}

TARGET_TREE = 90      # 补抽乔木/林团目标
TARGET_BUSH = 30      # 补抽灌木目标
MIN_TREE = 24.0
MIN_BUSH = 32.0


def fbm(rng, octaves, w, h):
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for cx, cy, wt in octaves:
        g = rng.random((cy, cx)).astype(np.float32)
        im = Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC)
        acc += np.asarray(im, dtype=np.float32) * wt
        wsum += wt
    acc /= wsum
    lo, hi = np.percentile(acc, 1), np.percentile(acc, 99)
    return np.clip((acc - lo) / max(hi - lo, 1e-6), 0.0, 1.0)


def main():
    rng = np.random.default_rng(SEED)

    # 草地基底 one-hot
    mask = np.asarray(Image.open(os.path.join(ROOT, "M7-STITCH", "validation",
                                              "stitch-onehot-2048x1152.png")).convert("RGB")
                      .resize((GW, GH), Image.BOX), dtype=np.float32) / 255.0
    grass, soil, rock = mask[..., 0], mask[..., 1], mask[..., 2]
    gsum = np.maximum(grass + soil + rock, 1e-4)
    grass_w = grass / gsum

    # 功能层 mask（底图 2048×1152）→ 降到工作网格
    def load_mask(name):
        im = Image.open(os.path.join(TEX, name)).convert("RGB").resize((GW, GH), Image.BOX)
        return np.asarray(im, dtype=np.float32) / 255.0

    road = load_mask("road_mask.png")[..., 0]
    field = load_mask("field_mask.png")[..., 0]
    water = load_mask("water_mask.png")[..., 0]

    dens = fbm(rng, [(8, 5, 0.45), (16, 9, 0.30), (32, 18, 0.15), (64, 36, 0.10)], GW, GH)
    con = fbm(rng, [(6, 4, 0.6), (12, 7, 0.4)], GW, GH)
    vnorm = np.linspace(0.0, 1.0, GH, dtype=np.float32)[:, None] * np.ones((1, GW), dtype=np.float32)
    conifer_score = 0.55 * con + 0.45 * (1.0 - vnorm)

    # 路网路肩膨胀（工作网格，1 cell = 8 世界 px）
    road_prot = road > EDGE_LO
    road_prot = road_prot | np.roll(road_prot, 1, 0) | np.roll(road_prot, -1, 0) \
        | np.roll(road_prot, 1, 1) | np.roll(road_prot, -1, 1)
    rad = int(np.ceil(ROAD_MARGIN / 8.0))
    road_band = road_prot.copy()
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            road_band |= np.roll(np.roll(road_prot, dy, 0), dx, 1)

    def in_village(x, y):
        d = ((x - VILLAGE["cx"]) / VILLAGE["rx"]) ** 2 + ((y - VILLAGE["cy"]) / VILLAGE["ry"]) ** 2
        return d < 1.0

    def feasible(x, y, is_bush):
        u = int(np.clip(round((x + WORLD_W / 2) / WORLD_W * GW), 0, GW - 1))
        v = int(np.clip(round((y + WORLD_H / 2) / WORLD_H * GH), 0, GH - 1))
        if grass_w[v, u] <= 0.82:
            return False
        if water[v, u] > THRESH or field[v, u] > FIELD_THRESH:
            return False
        if road[v, u] > THRESH or road_band[v, u]:
            return False
        if in_village(x, y) and not is_bush:
            return False
        return True

    # 现役 p2o 布局
    base = json.load(open(os.path.join(OUTDIR, "forest-layout-p2o.json"), encoding="utf-8"))
    placed = [dict(p) for p in base["sprites"]]

    # 空间哈希最小间距（与现役 48px 格一致）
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

    # 先把现役节点登记进间距哈希
    for p in placed:
        put(p["x"], p["y"], MIN_BUSH if p["id"].startswith("l3-bush") else MIN_TREE)

    def make(sid, x, y, s_lo=0.92, s_hi=1.10):
        s = float(rng.uniform(s_lo, s_hi))
        v = float(rng.uniform(0.94, 1.06))
        tint = [round(v * float(rng.uniform(0.97, 1.03)), 3), round(v, 3),
                round(v * float(rng.uniform(0.94, 1.02)), 3)]
        return {"id": sid, "x": round(x, 1), "y": round(y, 1), "scale": round(s, 3),
                "rot": 0.0, "flip": bool(rng.random() < 0.5), "tint": tint}

    # 候选池：整图均匀撒点
    NP = 60000
    px_ = rng.uniform(-WORLD_W / 2 + 40, WORLD_W / 2 - 40, NP)
    py_ = rng.uniform(-WORLD_H / 2 + 40, WORLD_H / 2 - 40, NP)

    def arr(a):
        u = np.clip(((px_ + WORLD_W / 2) / WORLD_W * GW).astype(int), 0, GW - 1)
        v = np.clip(((py_ + WORLD_H / 2) / WORLD_H * GH).astype(int), 0, GH - 1)
        return a[v, u]

    pg = arr(grass_w); pd = arr(dens); pc = arr(conifer_score)
    pw = arr(water); pf = arr(field); pr = arr(road); prb = arr(road_band)

    def feasible_pool(is_bush):
        ok = (pg > 0.82) & (pw <= THRESH) & (pf <= FIELD_THRESH) & (pr <= THRESH) & (~prb)
        # 聚落：非灌木禁入
        if not is_bush:
            dv = ((px_ - VILLAGE["cx"]) / VILLAGE["rx"]) ** 2 + ((py_ - VILLAGE["cy"]) / VILLAGE["ry"]) ** 2
            ok &= dv >= 1.0
        return ok

    def repopulate(target, min_spacing, is_bush, id_tree, id_bush):
        ok = feasible_pool(is_bush)
        dn = np.clip((pd - 0.55) / 0.45, 0.0, 1.0)
        weights = np.where(ok, dn ** 1.6 + 0.02, 0.0)
        pool = np.where(weights > 0)[0]
        added = []
        if pool.size == 0:
            return added
        p = weights[pool] ** 1.5; p = p / p.sum()
        for _ in range(target * 40):
            if len(added) >= target:
                break
            idx = int(rng.choice(pool, p=p))
            x, y = float(px_[idx]), float(py_[idx])
            if not far_enough(x, y, min_spacing):
                continue
            put(x, y, min_spacing)
            if is_bush:
                sid = "l3-bush-3q-d" if rng.random() < 0.45 else "l3-bush-3q-e"
                added.append(make(sid, x, y, 0.95, 1.15))
            else:
                if pc[idx] > 0.58:
                    sid = "l3-tree-conifer-3q-a" if rng.random() < 0.55 else "l3-tree-conifer-3q-b"
                else:
                    sid = id_tree[0] if rng.random() < 0.5 else id_tree[1]
                added.append(make(sid, x, y))
        return added

    added_tree = repopulate(TARGET_TREE, MIN_TREE, False,
                            ["l3-tree-broadleaf-3q-b", "l3-tree-broadleaf-3q-c"], None)
    added_bush = repopulate(TARGET_BUSH, MIN_BUSH, True, None, None)

    all_sprites = placed + added_tree + added_bush

    from collections import Counter
    cnt = Counter(p["id"] for p in all_sprites)
    stats = {"schema": "m8-forest-layout-p2p-stats-v1", "status": "CANDIDATE",
             "source_layout": "M8-FOREST/validation/forest-layout-p2o.json",
             "seed": SEED, "world": [int(WORLD_W), int(WORLD_H)],
             "before_p2o": 770, "after_p2o": len(placed), "after_p2p": len(all_sprites),
             "added_trees": len(added_tree), "added_bushes": len(added_bush),
             "counts_by_id": dict(cnt),
             "repopulate_params": {"target_tree": TARGET_TREE, "target_bush": TARGET_BUSH,
                                    "min_spacing_tree": MIN_TREE, "min_spacing_bush": MIN_BUSH,
                                    "mask_threshold": THRESH, "road_margin_world_px": ROAD_MARGIN},
             "open_items": "补密数量/密度权重为探针初值，待真人美术定版；碎石未补发；可行域内补抽是否补足避让损失、林带饱满度目标由正式分区接模拟层后决定。"}
    json.dump({"schema": "m8-forest-layout-p2p-v1", "seed": SEED,
               "world": [int(WORLD_W), int(WORLD_H)],
               "note": "p2p repopulation inside p2o avoidance feasible region; deterministic fBm-weighted draw, min spacing preserved; CANDIDATE/PROPOSED.",
               "sprites": all_sprites},
              open(os.path.join(OUTDIR, "forest-layout-p2p.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(stats, open(os.path.join(OUTDIR, "forest-layout-p2p-stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
