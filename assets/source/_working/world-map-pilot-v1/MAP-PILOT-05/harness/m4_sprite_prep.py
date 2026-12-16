# -*- coding: utf-8 -*-
"""M4 L3 装饰精灵预处理（MAP-PILOT-05, CANDIDATE）
输入：M4-SPRITES/downloads/gen-*.png（AI 生成候选，RGBA 透明底，1536²）
输出：
  validation/<name>-master-512.png      母版 512²，树冠占画布 92%，预乘 alpha 重采样
  validation/<name>-game-<crown>px.png  游戏尺寸：树冠目标像素（世界 px = max zoom-in 屏幕 px）
  validation/m4-sprites-sheet.png       色板/透明底对照表（叠在草地基色上）
  validation/m4-sprite-prep-stats.json  统计（alpha 覆盖、HSV、bbox、crown 像素）
比例依据：world-map-pipeline-standard-v1.0 §6.3.1 —— 树冠 44–60 屏幕 px @ max zoom-in（1 world px = 1 screen px）。
"""
import hashlib
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(ROOT, "M4-SPRITES", "downloads")
OUT = os.path.join(ROOT, "M4-SPRITES", "validation")
os.makedirs(OUT, exist_ok=True)

# name, 源文件, 游戏尺寸目标树冠直径(世界px), 用途
SPEC = [
    ("l3-tree-broadleaf-a", "gen-tree-broadleaf-a.png", 64, "阔叶树冠 A（浅色带小白花，偏亮）"),
    ("l3-tree-broadleaf-b", "gen-tree-broadleaf-b.png", 64, "阔叶树冠 B（深绿交错，偏暗，层次多）"),
    ("l3-forest-cluster-c", "gen-forest-cluster-c.png", 144, "林团 C（3–4 树冠叠压小树丛）"),
    ("l3-bush-cluster-d", "gen-bush-cluster-d.png", 36, "灌木/小树丛 D（带橙黄果点）"),
    # 第二批（2026-12-16，扩充模板池至 10）
    ("l3-tree-conifer-a", "gen-tree-conifer-a.png", 64, "针叶树 A（松/杉，深翠绿放射星形）"),
    ("l3-tree-conifer-b", "gen-tree-conifer-b.png", 60, "针叶树 B（云杉，偏黄绿针叶束）"),
    ("l3-tree-broadleaf-c", "gen-tree-broadleaf-c.png", 68, "阔叶树冠 C（橄榄黄绿圆润叶团）"),
    ("l3-tree-broadleaf-d", "gen-tree-broadleaf-d.png", 66, "阔叶树冠 D（深橄榄宽冠，边缘缺口）"),
    ("l3-bush-cluster-e", "gen-bush-cluster-e.png", 32, "灌木 E（低矮橄榄绿叶团，无花无果）"),
    ("l3-rock-pile-f", "gen-rock-pile-f.png", 50, "岩石堆 F（暖灰褐磐石小堆，带苔斑）"),
]
MASTER = 512
FILL = 0.92


def premul_resize(rgba: np.ndarray, size: int) -> np.ndarray:
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    p = np.concatenate([rgba[..., :3].astype(np.float32) * a, rgba[..., 3:4].astype(np.float32)], axis=-1)
    chans = []
    for c in range(4):
        im = Image.fromarray(np.clip(p[..., c], 0, 255).astype(np.float32), mode="F")
        chans.append(np.asarray(im.resize((size, size), Image.LANCZOS), dtype=np.float32))
    out = np.stack(chans, axis=-1)
    a2 = np.clip(out[..., 3:4], 0.0, 255.0) / 255.0
    rgb = np.where(a2 > 1e-4, out[..., :3] / np.maximum(a2, 1e-4), 0.0)
    res = np.concatenate([np.clip(rgb, 0, 255), np.clip(out[..., 3:4], 0, 255)], axis=-1)
    return np.round(res).astype(np.uint8)


def trim_square(rgba: np.ndarray, thr: int = 24) -> tuple:
    ys, xs = np.where(rgba[..., 3] > thr)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    ref = rgba[y0:y1, x0:x1]
    side = max(ref.shape[0], ref.shape[1])
    side = int(round(side / FILL))
    canvas = np.zeros((side, side, 4), dtype=np.uint8)
    oy = (side - ref.shape[0]) // 2
    ox = (side - ref.shape[1]) // 2
    canvas[oy:oy + ref.shape[0], ox:ox + ref.shape[1]] = ref
    return canvas, (int(x0), int(y0), int(x1), int(y1))


def hsv_stats(rgba: np.ndarray) -> dict:
    m = rgba[..., 3] > 128
    px = rgba[..., :3][m].astype(np.float32) / 255.0
    hsv = np.asarray(Image.fromarray((px.reshape(-1, 1, 3) * 255).astype(np.uint8)).convert("HSV"), dtype=np.float32) if False else None
    # 直接算 HSV
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    mx = px.max(1); mn = px.min(1); d = mx - mn
    h = np.zeros_like(mx)
    nz = d > 1e-6
    rm = nz & (mx == r); gm = nz & (mx == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6
    h[gm] = (b[gm] - r[gm]) / d[gm] + 2
    h[bm] = (r[bm] - g[bm]) / d[bm] + 4
    h = h * 60.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)
    return {
        "n": int(m.sum()),
        "H_mean": round(float(h.mean()), 1), "H_p10": round(float(np.percentile(h, 10)), 1), "H_p90": round(float(np.percentile(h, 90)), 1),
        "S_mean": round(float(s.mean()), 3), "V_mean": round(float(mx.mean()), 3), "V_p10": round(float(np.percentile(mx, 10)), 3), "V_p90": round(float(np.percentile(mx, 90)), 3),
        "rgb_mean": [round(float(px[:, i].mean() * 255), 1) for i in range(3)],
    }


def main():
    stats = {"schema": "m4-sprite-prep-stats-v1", "status": "CANDIDATE", "scale_baseline": "world-map-pipeline-standard §6.3.1: 1 world px = 1 screen px @ max zoom-in", "sprites": []}
    sheet_canvas_bg = (137, 150, 72)  # 近似草地均色，仅作对照背景
    tiles = []
    for name, src, crown, role in SPEC:
        p = os.path.join(DL, src)
        im = Image.open(p).convert("RGBA")
        raw = np.asarray(im)
        raw_sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
        sq, bbox = trim_square(raw)
        master = premul_resize(sq, MASTER)
        Image.fromarray(master, "RGBA").save(os.path.join(OUT, f"{name}-master-512.png"))
        # 游戏尺寸：canvas = round(crown / FILL)
        gc = int(round(crown / FILL))
        game = premul_resize(sq, gc)
        game = np.round(game).astype(np.uint8)
        Image.fromarray(game, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px.png"))
        # 暖色校正变体（候选）：向草地黄绿口径靠拢，R×1.10 G×1.03 B×0.86，去蓝青感；
        # 暗色模板（V_mean<0.34：针叶 A/B、阔叶 D、灌木 E）再加 gamma 0.84 提亮暗部，避免在草地上读成黑星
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
        st = {
            "id": name, "role": role, "source": src, "source_sha256": raw_sha, "source_size": [raw.shape[1], raw.shape[0]],
            "bbox_xyxy": list(bbox), "master": [MASTER, MASTER], "game_canvas_px": gc, "crown_px": crown,
            "hsv": base_hsv, "hsv_warm_variant": warm_hsv, "warm_grade": [1.10, 1.03, 0.86],
            "dark_lift_gamma": 0.84 if dark_lift else None,
            "alpha_frac_master": round(float((master[..., 3] < 10).mean()), 3),
        }
        stats["sprites"].append(st)
        print(name, "crown", crown, "canvas", gc, st["hsv"])
        # 对照 tile：把游戏尺寸精灵替换到 200x200 的草色底上、最近邻放大 2x 以便肉眼检查像素级轮廓
        tiles.append((name, crown, gc, game))
    # 对照表
    cell = 220; pad = 16
    W = cell * len(tiles) + pad * (len(tiles) + 1); H = cell + 2 * pad + 36
    sheet = Image.new("RGB", (W, H), (30, 30, 30))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(sheet)
    for i, (name, crown, gc, game) in enumerate(tiles):
        cx0 = pad + i * (cell + pad); cy0 = pad
        dr.rectangle([cx0, cy0, cx0 + cell - 1, cy0 + cell - 1], fill=sheet_canvas_bg)
        g = Image.fromarray(game, "RGBA")
        # 显示为“游戏尺寸 2× 最近邻放大”
        s2 = g.resize((min(gc * 2, cell - 8), min(gc * 2, cell - 8)), Image.NEAREST)
        sheet.paste(s2, (cx0 + (cell - s2.width) // 2, cy0 + (cell - s2.height) // 2), s2)
        dr.text((cx0 + 4, cy0 + cell + 6), f"{name}  crown={crown}px canvas={gc}px (shown 2x NN)", fill=(230, 230, 230))
    sheet.save(os.path.join(OUT, "m4-sprites-sheet.png"))
    with open(os.path.join(OUT, "m4-sprite-prep-stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()

