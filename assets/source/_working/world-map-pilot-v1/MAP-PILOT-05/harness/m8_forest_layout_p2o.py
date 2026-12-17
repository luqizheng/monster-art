# -*- coding: utf-8 -*-
"""M8 分布层避让重跑（MAP-PILOT-05，探针 p2o，CANDIDATE / PROPOSED）。

背景：原 M8 布局（seed 20261222）只按 one-hot 地形 mask 过滤，未避让后增的
L4 水路、L5 路网、农田与聚落环；扫描实测 770 节点中压路 30 / 压田 65 /
落水 31 / 落入聚落环 38。本脚本在同一份基础布局坐标上做确定性避让后处理：

  避让口径（PROPOSED 临时探针，待真人美术定版）：
    - 水面：禁止落精灵（wa > 0.20）；
    - 农田：禁止落精灵（fa > 0.20）；
    - 聚落环：禁止落乔木/林团；灌木允许（庭院绿篱预留，本轮不额外保留）；
    - 路网：先按路面覆盖阈值 0.20 直接禁入；覆盖 0.05–0.20 的边缘过渡带
      再做最小退避半径（road_margin 世界 px）检查，避免树冠骑上路肩。
  被移除节点不补发（本轮只验证避让干净程度；数量下降为预期结果，正式分区
  接模拟层后由分布层在可行域内重新加权补足）。

输入：现役 harness 部署布局（坐标 + 3q 精灵 id + scale/rot/flip/tint）
输出：M8-FOREST/validation/forest-layout-p2o.json（避让后）
      M8-FOREST/validation/forest-layout-p2o-stats.json（避让前后对照统计）
"""
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")
DEPLOY_LAYOUT = r"D:\kudi-godot\map-pilot05-p2n-m8-harness\forest-layout.json"
TEX = r"D:\kudi-godot\map-pilot05-p2n-m8-harness\textures"

WORLD_W, WORLD_H = 4096.0, 2304.0
THRESH = 0.20          # mask 覆盖判定阈值（与 shader 软边口径一致）
EDGE_LO = 0.05         # 路网边缘过渡带下限
ROAD_MARGIN = 14.0     # 路网边缘退避半径（世界 px，PROPOSED）
VILLAGE = {"cx": -820.0, "cy": -460.0, "rx": 389.0, "ry": 173.0}

BUSH_IDS = ("l3-bush",)
ROCK_IDS = ("l3-rock",)


def load_mask(name):
    im = Image.open(os.path.join(TEX, name)).convert("RGB")
    return np.asarray(im, dtype=np.float32) / 255.0


def main():
    road = load_mask("road_mask.png")[..., 0]
    field = load_mask("field_mask.png")[..., 0]
    water = load_mask("water_mask.png")[..., 0]

    def sample(mask, x, y):
        u = int(np.clip(round((x + WORLD_W / 2) / 2.0), 0, mask.shape[1] - 1))
        v = int(np.clip(round((y + WORLD_H / 2) / 2.0), 0, mask.shape[0] - 1))
        return float(mask[v, u])

    # 路网边缘带：对覆盖 > EDGE_LO 的像素做 3×3 邻域膨胀，得到路肩禁区。
    H, Wd = road.shape
    road_prot = road > EDGE_LO
    road_prot = road_prot | np.roll(road_prot, 1, 0) | np.roll(road_prot, -1, 0) \
        | np.roll(road_prot, 1, 1) | np.roll(road_prot, -1, 1)

    def in_village(x, y):
        d = ((x - VILLAGE["cx"]) / VILLAGE["rx"]) ** 2 + ((y - VILLAGE["cy"]) / VILLAGE["ry"]) ** 2
        return d < 1.0

    def road_block(x, y):
        u = int(np.clip(round((x + WORLD_W / 2) / 2.0), 0, Wd - 1))
        v = int(np.clip(round((y + WORLD_H / 2) / 2.0), 0, H - 1))
        if road[v, u] > THRESH:
            return True
        # 路肩过渡带：按退避半径在栅格邻域内检查是否踩到路肩膨胀区。
        rad_px = int(np.ceil(ROAD_MARGIN / 2.0))
        ys = slice(max(0, v - rad_px), min(H, v + rad_px + 1))
        xs = slice(max(0, u - rad_px), min(Wd, u + rad_px + 1))
        return bool(road_prot[ys, xs].any())

    layout = json.load(open(DEPLOY_LAYOUT, encoding="utf-8"))
    sprites = layout["sprites"]

    keep, removed = [], []
    reasons = {"water": 0, "field": 0, "village": 0, "road": 0}
    for p in sprites:
        x, y = float(p["x"]), float(p["y"])
        sid = p["id"]
        is_bush = sid.startswith(BUSH_IDS)
        is_rock = sid.startswith(ROCK_IDS)
        reasons_here = []
        if sample(water, x, y) > THRESH:
            reasons_here.append("water")
        if sample(field, x, y) > THRESH:
            reasons_here.append("field")
        if road_block(x, y):
            reasons_here.append("road")
        # 聚落环：仅乔木/林团禁入；灌木保留（庭院植被预留）；碎石不进环。
        if in_village(x, y):
            if not is_bush:
                reasons_here.append("village")
        if reasons_here:
            removed.append({**p, "reasons": reasons_here})
            for r in reasons_here:
                reasons[r] += 1
        else:
            keep.append(p)

    out = {"schema": "m8-forest-layout-p2o-v1",
           "seed": layout.get("seed", 20261222),
           "world": layout.get("world", [int(WORLD_W), int(WORLD_H)]),
           "note": "p2o avoidance pass: sprites removed from water/fields/road-settlement; bush kept in village as reserved courtyard greenery; removed nodes are NOT re-densely repopulated this round (PROPOSED, CANDIDATE).",
           "avoidance_params": {"threshold": THRESH, "road_edge_low": EDGE_LO,
                                "road_margin_world_px": ROAD_MARGIN, "village": VILLAGE},
           "sprites": keep}
    json.dump(out, open(os.path.join(OUTDIR, "forest-layout-p2o.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    def count(items, pred):
        return sum(1 for q in items if pred(q["id"]))

    stats = {"schema": "m8-forest-layout-p2o-stats-v1", "status": "CANDIDATE",
             "source_layout": "deployed p2n forest-layout.json (seed 20261222)",
             "before": {"total": len(sprites),
                        "trees_and_clusters": count(sprites, lambda s: not s.startswith(BUSH_IDS) and not s.startswith(ROCK_IDS)),
                        "bushes": count(sprites, lambda s: s.startswith(BUSH_IDS)),
                        "rocks": count(sprites, lambda s: s.startswith(ROCK_IDS))},
             "after": {"total": len(keep),
                       "trees_and_clusters": count(keep, lambda s: not s.startswith(BUSH_IDS) and not s.startswith(ROCK_IDS)),
                       "bushes": count(keep, lambda s: s.startswith(BUSH_IDS)),
                       "rocks": count(keep, lambda s: s.startswith(ROCK_IDS))},
             "removed": len(removed), "removal_reasons": reasons,
             "removed_samples": [{k: q[k] for k in ("id", "x", "y", "reasons")} for q in removed[:20]],
             "open_items": "避让半径/作物内是否允许零星孤树/聚落庭院树口径待真人美术定版；可行域内是否补足被移节点数量由正式分区接模拟层后决定。"}
    json.dump(stats, open(os.path.join(OUTDIR, "forest-layout-p2o-stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
