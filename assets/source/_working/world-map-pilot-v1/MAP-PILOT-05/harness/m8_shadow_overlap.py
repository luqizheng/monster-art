# -*- coding: utf-8 -*-
"""p2w 阴影重叠「软上限」：按邻域密度逐精灵衰减阴影强度（PROPOSED）。

背景（p2t–p2v 遗留 OPEN）：阴影用独立 Sprite2D + blend_mul 乘色叠加，重叠处逐层相乘——密林里
N 层影子叠成 N 次幂，越密越黑、无上限。

做法（零渲染改动，只在搭场景时给每个阴影精灵的 strength 乘一个衰减系数 f_i）：
  - 每个阴影投射体 i（树/林团/灌木/碎石/芦苇）的足迹半径 R_i = FOOT_R × 冠幅宽 × scale；
  - 与邻居 j 的重叠权重 w_ij = strength_j × clamp(1 − d_ij / (R_i + R_j), 0, 1)，d_ij = 两者阴影中心距离；
  - 邻域密度 D_i = Σ_{j≠i} w_ij；
  - 衰减 f_i = 1 / (1 + D_i / C_CAP)。孤立精灵 D=0 → f=1（不变）；拥挤处逐级减弱，使叠加后的
    总覆盖度有软上限，密林核心不再幂次变黑。

输出：`<p2w harness>/textures/shadow-overlap-atten.json`
  {"schema": "shadow-overlap-atten-v1", "params": {...}, "factors": [f_0, f_1, ...]}（与 forest-layout.json sprites 同序）
并做离线覆盖度模拟（半分辨率 2048×1152；树类剪影贴图按实际放置合成 Σ a_i·f_i），打印衰减前后
覆盖度分位数，用于定 C_CAP（不带参数时只打印不同 C_CAP 的对照，不写文件；带 C_CAP 时写文件）。

用法：python harness/m8_shadow_overlap.py [C_CAP]
"""
import json
import os
import sys
import numpy as np
from PIL import Image

HARNESS = r"D:\kudi-godot\map-pilot05-p2w-m8-harness"
TEX = os.path.join(HARNESS, "textures")

# 与 main.gd 一致
SHADOW = {"tree": [0.30, 0.10, 1.00, 0.60], "bush": [0.25, 0.08, 0.45, 0.55], "scree": [0.20, 0.06, 0.35, 0.45]}
SHADOW_GROUP = {
    "l3-tree-broadleaf-3q-b": "tree", "l3-tree-broadleaf-3q-c": "tree",
    "l3-tree-conifer-3q-a": "tree", "l3-tree-conifer-3q-b": "tree", "l3-forest-cluster-3q-c": "tree",
    "l3-bush-3q-e": "bush", "l3-bush-3q-d": "bush", "l3-rock-scree-3q-b": "scree",
    "l3-reed-cattail-a": "bush", "l3-reed-bundle-a": "bush",
}
SPRITE_FILES = {
    "l3-tree-broadleaf-3q-b": ["l3-tree-broadleaf-3q-b-game-64px-warm.png", 35.5, [1.7, -31.0]],
    "l3-tree-broadleaf-3q-c": ["l3-tree-broadleaf-3q-c-game-68px-warm.png", 37.5, [-1.5, -31.0]],
    "l3-tree-conifer-3q-a": ["l3-tree-conifer-3q-a-game-64px-warm.png", 35.5, [0.8, -31.0]],
    "l3-tree-conifer-3q-b": ["l3-tree-conifer-3q-b-game-60px-warm.png", 33.0, [1.6, -28.5]],
    "l3-forest-cluster-3q-c": ["l3-forest-cluster-3q-c-game-144px-warm.png", 78.5, [-0.5, -58.5]],
    "l3-bush-3q-e": ["l3-bush-3q-e-game-32px-warm.png", 18.5, [1.0, -9.5]],
    "l3-bush-3q-d": ["l3-bush-3q-d-game-36px-warm.png", 20.0, [0.1, -13.5]],
    "l3-rock-scree-3q-b": ["l3-rock-scree-3q-b-game-50px.png", 27.0, [2.7, -14.0]],
    "l3-reed-cattail-a": ["l3-reed-cattail-a-game-34px-warm.png", 18.5, [0.0, 0.0]],
    "l3-reed-bundle-a": ["l3-reed-bundle-a-game-30px-warm.png", 16.5, [0.0, 0.0]],
}
FOOT_R = 0.55      # 足迹半径 = FOOT_R × 冠幅宽 × scale（阴影足迹宽约 1.2 冠幅）
C_CAP = 0.70       # 软上限系数：f = 1/(1 + D/C)


def sprite_crown(sid):
    """按 main.gd 同法（alpha>40 的 bbox 宽）从精灵图算冠幅宽。"""
    fn = SPRITE_FILES[sid][0]
    a = np.asarray(Image.open(os.path.join(TEX, "sprites", fn)).convert("RGBA"))[..., 3]
    cols = np.where((a > 40).any(axis=0))[0]
    return float(cols.max() - cols.min())


def geom(p, meta, crowns):
    """返回 (阴影中心 x, y, 足迹半径, strength, 树类贴图 entry 或 None, 剪影signed)"""
    sid = p["id"]
    g = SHADOW_GROUP.get(sid)
    if g is None:
        return None
    s = float(p["scale"]); x = float(p["x"]); y = float(p["y"]); st = float(SHADOW[g][2])
    if sid in meta:
        m = meta[sid]
        if bool(p["flip"]):
            m = m["flip"]
        ox, oy = m["origin"]; w, h = m["size"]
        cx = x + (ox - w / 2.0) * s
        cy = y + (oy - h / 2.0) * s
        crown = float(m["crown"])
        return cx, cy, FOOT_R * crown * s, st, m
    crown = crowns[sid]
    sh = SHADOW[g]
    cx = x + sh[0] * crown * s
    cy = y + sh[1] * crown * s
    return cx, cy, FOOT_R * crown * s, st, None


def density_factors(geoms, C):
    n = len(geoms)
    xs = np.array([g[0] for g in geoms]); ys = np.array([g[1] for g in geoms])
    rr = np.array([g[2] for g in geoms]); st = np.array([g[3] for g in geoms])
    D = np.zeros(n)
    for i in range(n):
        dx = xs - xs[i]; dy = ys - ys[i]
        d = np.sqrt(dx * dx + dy * dy)
        w = st * np.clip(1.0 - d / (rr + rr[i]), 0.0, 1.0)
        w[i] = 0.0
        D[i] = w.sum()
    return 1.0 / (1.0 + D / C), D


def rasterize(sprites, meta, crowns, factors, GX=2048, GY=1152):
    """树类剪影阴影覆盖度累加（半分辨率，世界 [-2048,2048)×[-1152,1152) → 2 world px / grid px）。"""
    acc = np.zeros((GY, GX), np.float32)
    cache = {}
    for i, p in enumerate(sprites):
        sid = p["id"]
        if sid not in meta:
            continue
        s = float(p["scale"]); x = float(p["x"]); y = float(p["y"])
        m = meta[sid]
        if bool(p["flip"]):
            m = m["flip"]
        key = m["file"]
        if key not in cache:
            cache[key] = Image.open(os.path.join(TEX, key)).convert("RGBA")
        im = cache[key]
        ox, oy = m["origin"]; w, h = m["size"]
        cwx = x + (ox - w / 2.0) * s; cwy = y + (oy - h / 2.0) * s
        ow = max(1, int(round(w * s / 2.0))); oh = max(1, int(round(h * s / 2.0)))
        a = np.asarray(im.resize((ow, oh), Image.BILINEAR))[..., 3].astype(np.float32) / 255.0
        gx0 = int(round((cwx + 2048.0) / 2.0 - ow / 2.0)); gy0 = int(round((cwy + 1152.0) / 2.0 - oh / 2.0))
        x0 = max(0, gx0); y0 = max(0, gy0); x1 = min(GX, gx0 + ow); y1 = min(GY, gy0 + oh)
        if x1 <= x0 or y1 <= y0:
            continue
        acc[y0:y1, x0:x1] += a[y0 - gy0:y1 - gy0, x0 - gx0:x1 - gx0] * factors[i]
    return acc


def report(tag, cov):
    m = cov > 0.05
    v = cov[m]
    print("%-22s cover_px=%7d max=%.3f p99.9=%.3f p99=%.3f p95=%.3f mean=%.3f | >1.0: %d px, >1.5: %d px" % (
        tag, int(m.sum()), float(v.max()), float(np.percentile(v, 99.9)), float(np.percentile(v, 99)),
        float(np.percentile(v, 95)), float(v.mean()), int((cov > 1.0).sum()), int((cov > 1.5).sum())))


def main():
    global C_CAP
    layout = json.load(open(os.path.join(HARNESS, "forest-layout.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TEX, "shadow-crown-meta.json"), encoding="utf-8"))
    sprites = layout["sprites"]
    crowns = {sid: sprite_crown(sid) for sid in SPRITE_FILES}
    print("crowns:", {k.split("-", 1)[1]: round(v, 1) for k, v in crowns.items()})
    geoms = []
    idx_map = []
    for i, p in enumerate(sprites):
        g = geom(p, meta, crowns)
        if g is not None:
            geoms.append(g); idx_map.append(i)
    print("shadow casters:", len(geoms), "of", len(sprites))

    write = len(sys.argv) > 1
    c_list = [float(sys.argv[1])] if write else [1e9, 1.20, 0.90, 0.70, 0.55, 0.45]
    for C in c_list:
        C_CAP = C
        f, D = density_factors(geoms, C)
        # 逐精灵 factors：构造与 sprites 同序的衰减数组
        full = [1.0] * len(sprites)
        for k, i in enumerate(idx_map):
            full[i] = float(f[k])
        cov = rasterize(sprites, meta, crowns, full)
        report("C=%s" % ("inf" if C > 1e8 else "%.2f" % C), cov)
        if write:
            print("factor min=%.3f median=%.3f : isolated(>0.95) %d, <0.75 %d, <0.5 %d" % (
                float(f.min()), float(np.median(f)), int((f > 0.95).sum()), int((f < 0.75).sum()), int((f < 0.5).sum())))
            out = {"schema": "shadow-overlap-atten-v1", "status": "PROPOSED",
                   "scope": "密林重叠乘色软上限：逐阴影精灵 strength 衰减系数（邻域密度）",
                   "params": {"C_CAP": C, "FOOT_R": FOOT_R, "formula": "f_i = 1/(1 + D_i/C_CAP); D_i = sum_j strength_j * clamp(1 - d_ij/(R_i+R_j), 0, 1); R = FOOT_R*crown*scale",
                              "casters": len(geoms)}, "factors": [round(v, 4) for v in full]}
            json.dump(out, open(os.path.join(TEX, "shadow-overlap-atten.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()