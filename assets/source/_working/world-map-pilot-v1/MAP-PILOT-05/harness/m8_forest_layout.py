# -*- coding: utf-8 -*-
"""M8 程序化森林/岩石分布层（MAP-PILOT-05，CANDIDATE）

用 M7 的 one-hot 地形 mask（R=草 G=土 B=岩）+ 确定性 fBm 密度场，输出整张世界的
L3 精灵布局 JSON（世界坐标，中心原点），替代 M4 的手工占位放置。

规则（PROPOSED）：
  - 只落在草地权重 g > 0.82 的位置（不吃进裸土/裸岩与过渡带核心）；
  - 森林密度场 D = fBm(8:5:.45, 16:9:.30, 32:18:.15, 64:36:.10)，1–99 分位归一；
    草地内 D 的分位阈值：t_fringe=q55、t_core=q75；
  - 候选池整图均匀 60000 点，按密度权重抽（w^1.5）后做最小间距抽稀：
      林团 C → 核心林带（D>t_core 权重随超出量上升），52 个，间距 66；
      树     → D>=t_fringe，权重 (D−t_fringe)^1.6 归一，660 棵，间距 24；
      灌木   → 林缘高斯带 D≈t_fringe−0.035 ±0.085，165 丛，间距 32；
      岩石堆 → 草地紧邻裸岩（rock 权重 0.02–0.35、g>=0.62、D>=0.46），48 个，间距 42；
  - 针叶/阔叶生物群系：conifer_score = 0.55*fBm(6:4) + 0.45*(1−v_norm)，>0.58 取针叶（A/B 55:45），
    否则阔叶（A/B/C/D 各 26/26/26/22%）。
输出：
  validation/forest-layout.json         {"sprites":[{"id","x","y","scale","rot","flip","tint"}]}
  validation/forest-layout-stats.json   统计
  validation/forest-density-preview.png 1024×576 密度底 + 散点
"""
import json
import os
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")
os.makedirs(OUTDIR, exist_ok=True)
MASK_PATH = os.path.join(ROOT, "M7-STITCH", "validation", "stitch-onehot-2048x1152.png")
SEED = 20261222
WORLD_W, WORLD_H = 4096.0, 2304.0
GW, GH = 512, 288  # 工作网格（1 cell = 8 世界 px）


def fbm(rng: np.random.Generator, octaves, w: int, h: int) -> np.ndarray:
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
    mask = np.asarray(Image.open(MASK_PATH).convert("RGB").resize((GW, GH), Image.BOX), dtype=np.float32) / 255.0
    grass, soil, rock = mask[..., 0], mask[..., 1], mask[..., 2]
    gsum = np.maximum(grass + soil + rock, 1e-4)
    grass_w = grass / gsum
    rock_w = rock / gsum

    dens = fbm(rng, [(8, 5, 0.45), (16, 9, 0.30), (32, 18, 0.15), (64, 36, 0.10)], GW, GH)
    con = fbm(rng, [(6, 4, 0.6), (12, 7, 0.4)], GW, GH)
    vnorm = np.linspace(0.0, 1.0, GH, dtype=np.float32)[:, None] * np.ones((1, GW), dtype=np.float32)
    conifer_score = 0.55 * con + 0.45 * (1.0 - vnorm)

    gvals = dens[grass_w > 0.85]
    t_fringe = float(np.quantile(gvals, 0.55))
    t_core = float(np.quantile(gvals, 0.75))
    print("t_core", round(t_core, 3), "t_fringe", round(t_fringe, 3), "grass px", gvals.size)

    placed = []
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

    def make(sid, x, y, s_lo=0.92, s_hi=1.10):
        s = float(rng.uniform(s_lo, s_hi))
        v = float(rng.uniform(0.94, 1.06))
        tint = [round(v * float(rng.uniform(0.97, 1.03)), 3), round(v, 3), round(v * float(rng.uniform(0.94, 1.02)), 3)]
        return {"id": sid, "x": round(x, 1), "y": round(y, 1), "scale": round(s, 3),
                "rot": round(float(rng.uniform(0, 360)), 1), "flip": bool(rng.random() < 0.5), "tint": tint}

    # 候选池：整图均匀撒点，按密度场加权抽取（权重 → 成片林带而非均匀散布）
    NP = 60000
    px_ = rng.uniform(-WORLD_W / 2 + 40, WORLD_W / 2 - 40, NP)
    py_ = rng.uniform(-WORLD_H / 2 + 40, WORLD_H / 2 - 40, NP)

    def N_ARRAY(arr):
        u = (px_ + WORLD_W / 2) / WORLD_W
        v = (py_ + WORLD_H / 2) / WORLD_H
        return arr[np.clip((v * GH).astype(int), 0, GH - 1), np.clip((u * GW).astype(int), 0, GW - 1)]

    pg = N_ARRAY(grass_w); pd = N_ARRAY(dens); pr = N_ARRAY(rock_w); pc = N_ARRAY(conifer_score)
    ok = pg >= 0.82
    dn = np.clip((pd - t_fringe) / max(1.0 - t_fringe, 1e-6), 0.0, 1.0)
    dn_core = np.clip((pd - t_core) / max(1.0 - t_core, 1e-6), 0.0, 1.0)

    def draw(weights, count, spacing, filter_fn=None):
        w = weights.copy()
        if filter_fn is not None:
            w = w * filter_fn
        w = np.where(ok, np.maximum(w, 0.0), 0.0)
        pool = np.where(w > 0)[0]
        if pool.size == 0:
            return []
        p = w[pool] ** 1.5
        p = p / p.sum()
        got = []
        for _ in range(count * 40):
            if len(got) >= count:
                break
            idx = int(rng.choice(pool, p=p))
            x, y = float(px_[idx]), float(py_[idx])
            if not far_enough(x, y, spacing):
                continue
            put(x, y, spacing)
            got.append(idx)
        return got

    # 1) 林团 C：核心林带
    for idx in draw(dn_core, 52, 66):
        placed.append(make("l3-forest-cluster-c", float(px_[idx]), float(py_[idx]), 0.95, 1.10))

    # 2) 树：D>=t_fringe，权重随密度上升
    weights_tree = np.where(pd >= t_fringe, dn ** 1.6 + 0.02, 0.0)
    conifer_ct = 0
    for idx in draw(weights_tree, 660, 24):
        x, y = float(px_[idx]), float(py_[idx])
        if pc[idx] > 0.58:
            sid = "l3-tree-conifer-a" if rng.random() < 0.55 else "l3-tree-conifer-b"
            conifer_ct += 1
        else:
            r = rng.random()
            sid = "l3-tree-broadleaf-a" if r < 0.26 else ("l3-tree-broadleaf-b" if r < 0.52 else ("l3-tree-broadleaf-c" if r < 0.78 else "l3-tree-broadleaf-d"))
        placed.append(make(sid, x, y))
    n_tree = conifer_ct + sum(1 for q in placed if q["id"].startswith("l3-tree-broadleaf"))

    # 3) 灌木 D/E：林缘高斯带
    weights_bush = np.exp(-((pd - (t_fringe - 0.035)) / 0.085) ** 2) + np.where(pd >= t_core, 0.10, 0.0)
    for idx in draw(weights_bush, 165, 32):
        sid = "l3-bush-cluster-d" if rng.random() < 0.45 else "l3-bush-cluster-e"
        placed.append(make(sid, float(px_[idx]), float(py_[idx]), 0.95, 1.15))

    # 4) 岩石堆 F：草地紧邻裸岩
    def f_rock():
        return np.where((pr >= 0.02) & (pr <= 0.50) & (pg >= 0.58) & (pd >= 0.38), 1.0, 0.0)

    for idx in draw(np.ones(NP), 48, 42, f_rock()):
        placed.append(make("l3-rock-pile-f", float(px_[idx]), float(py_[idx]), 0.85, 1.10))

    n_bush = sum(1 for q in placed if q["id"].startswith("l3-bush"))
    n_rock = sum(1 for q in placed if q["id"] == "l3-rock-pile-f")

    # 统计
    cnt = Counter(p["id"] for p in placed)
    # 王冠: demo 实测孤立树冠 58-72 px → 2026-12-16 P1 修订为 60-68 px（v0.2.1）
    crown = {"l3-tree-broadleaf-a": 64, "l3-tree-broadleaf-b": 64, "l3-tree-broadleaf-c": 68, "l3-tree-broadleaf-d": 66,
             "l3-tree-conifer-a": 64, "l3-tree-conifer-b": 60, "l3-forest-cluster-c": 144,
             "l3-bush-cluster-d": 36, "l3-bush-cluster-e": 32, "l3-rock-pile-f": 50}
    area = sum(np.pi * (crown[p["id"]] / 2.0) ** 2 * p["scale"] ** 2 for p in placed if p["id"].startswith("l3-tree-") or p["id"] == "l3-forest-cluster-c")
    cover = area / (WORLD_W * WORLD_H)
    stats = {"schema": "m8-forest-layout-stats-v1", "status": "CANDIDATE", "seed": SEED,
             "world": [int(WORLD_W), int(WORLD_H)], "work_grid": [GW, GH],
             "density_thresholds": {"t_core": round(t_core, 4), "t_fringe": round(t_fringe, 4)},
             "mask_source": "M7-STITCH/validation/stitch-onehot-2048x1152.png",
             "counts_total": len(placed), "counts_by_id": dict(cnt),
             "conifer_share_of_trees": round(conifer_ct / max(n_tree, 1), 3),
             "trees": n_tree, "bushes": n_bush, "rock_piles": n_rock,
             "tree_and_cluster_area_share": round(float(cover), 4),
             "spacing_min_px": {"tree": 24, "cluster": 66, "bush": 32, "rock": 42},
             "biome_thresholds": {"conifer_score": 0.58}}
    with open(os.path.join(OUTDIR, "forest-layout.json"), "w", encoding="utf-8") as f:
        json.dump({"schema": "m8-forest-layout-v1", "seed": SEED, "world": [int(WORLD_W), int(WORLD_H)], "sprites": placed}, f, ensure_ascii=False)
    with open(os.path.join(OUTDIR, "forest-layout-stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))

    # 预览图：密度场灰度 + mask 淡色 + 散点
    base = np.zeros((GH, GW, 3), dtype=np.float32)
    base[..., 1] = grass_w * 0.55
    base[..., 0] = soil * 0.55 + 0.06
    base[..., 2] = rock_w * 0.55
    base += (dens[..., None] * 0.35)
    prev = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), "RGB").resize((1024, 576), Image.BILINEAR)
    dr = ImageDraw.Draw(prev)
    colmap = {"l3-tree-conifer-a": (20, 70, 30), "l3-tree-conifer-b": (30, 95, 40),
              "l3-tree-broadleaf-a": (150, 190, 60), "l3-tree-broadleaf-b": (90, 150, 50),
              "l3-tree-broadleaf-c": (190, 200, 70), "l3-tree-broadleaf-d": (60, 100, 45),
              "l3-forest-cluster-c": (10, 60, 35), "l3-bush-cluster-d": (170, 170, 60),
              "l3-bush-cluster-e": (130, 140, 70), "l3-rock-pile-f": (200, 190, 175)}
    for p in placed:
        px = (p["x"] + WORLD_W / 2) / WORLD_W * 1024
        py = (p["y"] + WORLD_H / 2) / WORLD_H * 576
        r = 4 if p["id"] == "l3-forest-cluster-c" else (1 if p["id"].startswith("l3-bush") else 2)
        dr.ellipse([px - r, py - r, px + r, py + r], fill=colmap[p["id"]])
    prev.save(os.path.join(OUTDIR, "forest-density-preview.png"))


if __name__ == "__main__":
    main()
