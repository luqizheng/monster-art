# -*- coding: utf-8 -*-
"""L5 路网 mask 探针：主干土路 + 岔路 + 聚落环路，确定性路径（CANDIDATE / PROPOSED）。

底图 2048×1152（1 px = 2 世界 px）。输出 RGBA mask：
  R = 路面覆盖强度（0..1，软边）；G = 路面宽度/磨损（0 边缘 → 1 路心，占位）；B/A 留空。
土路材质由 shader 按 R/G 混合；本脚本不发明最终路网事实，路径几何为探针占位。
正式路网须接模拟层路网 mask，不在画面层自行决定聚落兴衰与走向。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M7-STITCH" / "validation"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 2048, 1152
SEED = 20261227


def smooth_noise(rng, gw, gh, w, h):
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def main():
    rng = np.random.default_rng(SEED)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = 6.0  # 软边半带宽（底图 px）

    def polyline_mask(pts, half_w, perturb):
        """多点折线 SDF → 软 mask；pts 为归一化坐标列表。返回覆盖强度。"""
        segs = []
        for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
            ax *= W; ay *= H; bx *= W; by *= H
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            t = np.clip(((xs - ax) * dx + (ys - ay) * dy) / L2, 0.0, 1.0)
            px, py = ax + t * dx, ay + t * dy
            dist = np.hypot(xs - px, ys - py)
            segs.append(dist)
        dist = np.minimum.reduce(segs)
        dist += perturb * smooth_noise(rng, 16, 9, W, H)
        return smoothstep(0.5 - (dist - half_w) / (2.0 * edge))

    # 主干：左下 → 右上斜向土路，折线略带弯曲
    main_pts = [(0.08, 0.92), (0.30, 0.74), (0.52, 0.58), (0.72, 0.40), (0.95, 0.24)]
    main = polyline_mask(main_pts, 11.0, 5.0)

    # 岔路 1：主干中段向东上折，连向右侧聚落占位
    branch1 = polyline_mask([(0.52, 0.58), (0.60, 0.46), (0.66, 0.34), (0.70, 0.30)], 8.0, 4.0)
    # 岔路 2：主干中段向西下折，连向左侧农田占位
    branch2 = polyline_mask([(0.30, 0.74), (0.22, 0.82), (0.16, 0.90)], 8.0, 4.0)

    # 聚落环路：椭圆环线（房屋组团占位，本轮不画房屋）；落在草地，避开裸岩丘陵与裸土斑块。
    cx, cy, rx, ry = 0.30 * W, 0.30 * H, 0.095 * W, 0.075 * H
    ring = np.abs(np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2) - 1.0)
    ring_dist = ring * min(rx, ry)
    ring_mask = smoothstep(0.5 - (ring_dist - 8.0) / (2.0 * edge))

    road = np.clip(np.maximum.reduce([main, branch1, branch2, ring_mask]), 0.0, 1.0)

    # 路面磨损：路心最实，边缘渐弱；叠一层低频斑驳
    worn = smoothstep((road - 0.4) / 0.6)
    patch = 0.5 + 0.5 * smooth_noise(rng, 12, 7, W, H)
    worn = np.clip(worn * (0.8 + 0.2 * patch), 0.0, 1.0)

    r8 = (road * 255.0).clip(0, 255).astype(np.uint8)
    g8 = (worn * 255.0).clip(0, 255).astype(np.uint8)
    b8 = np.zeros_like(r8)
    a8 = np.full_like(r8, 255)
    Image.fromarray(np.stack([r8, g8, b8, a8], axis=-1), mode="RGBA").save(OUT / "road-mask-2048x1152.png")

    rep = {
        "seed": SEED, "size": [W, H], "world_size": [4096, 2304],
        "encoding": "RGBA road mask: R=road coverage (soft), G=surface wear 0 edge->1 center, B/A reserved",
        "features": {"main": "diagonal lower-left to upper-right, half-width 11 base px",
                     "branches": ["east to settlement placeholder", "west to field placeholder"],
                     "settlement_ring": "ellipse loop rx 0.105W ry 0.085H, half-width 8 base px"},
        "road_fraction": round(float((road > 0.99).mean()), 4),
        "wear_mean": round(float(worn[road > 0.5].mean()), 4) if (road > 0.5).any() else 0.0,
        "palette_ref_demo": {"road_median_rgb": [173, 151, 76], "note": "demo 抽样混入麦田，仅暖棕偏黄起点，待美术定版"},
        "note": "CANDIDATE 探针；路网走向/带宽/聚落位置为 PROPOSED 占位，不代表最终世界路网；正式路网接模拟层；聚落/房屋由建筑套件另接。",
    }
    (OUT / "road-mask-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
