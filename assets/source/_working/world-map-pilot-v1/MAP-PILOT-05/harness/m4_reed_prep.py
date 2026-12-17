# -*- coding: utf-8 -*-
"""岸线专用芦苇/香蒲精灵预处理（MAP-PILOT-05, CANDIDATE）

复用 m4_sprite_prep 的确定性后处理：去空边 → 居中方形 → 预乘 alpha Lanczos 重采样 → 暖色校正。
输入：M4-SPRITES/downloads/gen-reed-*.png（AI 生成候选，RGBA 透明底，1536²）
输出：
  validation/<name>-master-512.png      母版 512²
  validation/<name>-game-<crown>px.png  裸色游戏尺寸
  validation/<name>-game-<crown>px-warm.png  暖色校正变体（送入 harness）
比例依据：§6.3.1 岸线草灌类 28–36 世界 px @ max zoom-in。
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

# name, 源文件, 游戏尺寸目标冠幅(世界px), 用途
SPEC = [
    ("l3-reed-cattail-a", "gen-reed-cattail-a.png", 34, "香蒲 A（高茎带褐色蒲棒，岸线点缀）"),
    ("l3-reed-bundle-a", "gen-reed-bundle-a.png", 30, "芦苇丛 A（细高叶丛带浅褐穗，岸线草灌）"),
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
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    mx = px.max(1); mn = px.min(1); d = mx - mn
    h = np.zeros_like(mx); nz = d > 1e-6
    rm = nz & (mx == r); gm = nz & (mx == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6
    h[gm] = (b[gm] - r[gm]) / d[gm] + 2
    h[bm] = (r[bm] - g[bm]) / d[bm] + 4
    h = h * 60.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)
    return {"n": int(m.sum()), "H_mean": round(float(h.mean()), 1),
            "S_mean": round(float(s.mean()), 3), "V_mean": round(float(mx.mean()), 3),
            "rgb_mean": [round(float(px[:, i].mean() * 255), 1) for i in range(3)]}


def main():
    stats = {"schema": "m4-reed-prep-stats-v1", "status": "CANDIDATE",
             "scale_baseline": "§6.3.1 岸线草灌 28–36 world px @ max zoom-in", "sprites": []}
    for name, src, crown, role in SPEC:
        p = os.path.join(DL, src)
        im = Image.open(p).convert("RGBA")
        raw = np.asarray(im)
        raw_sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
        sq, bbox = trim_square(raw)
        master = premul_resize(sq, MASTER)
        Image.fromarray(master, "RGBA").save(os.path.join(OUT, f"{name}-master-512.png"))
        gc = int(round(crown / FILL))
        game = premul_resize(sq, gc)
        Image.fromarray(game, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px.png"))
        warm = game.copy()
        wf = warm[..., :3].astype(np.float32) * np.array([1.10, 1.03, 0.86], dtype=np.float32)
        warm[..., :3] = np.clip(np.round(wf), 0, 255).astype(np.uint8)
        Image.fromarray(warm, "RGBA").save(os.path.join(OUT, f"{name}-game-{crown}px-warm.png"))
        st = {"id": name, "role": role, "source": src, "source_sha256": raw_sha,
              "source_size": [raw.shape[1], raw.shape[0]], "bbox_xyxy": list(bbox),
              "master": [MASTER, MASTER], "game_canvas_px": gc, "crown_px": crown,
              "hsv": hsv_stats(master), "hsv_warm_variant": hsv_stats(np.asarray(
                  Image.fromarray(warm, "RGBA").resize((MASTER, MASTER), Image.NEAREST))),
              "warm_grade": [1.10, 1.03, 0.86], "alpha_frac_master": round(float((master[..., 3] < 10).mean()), 3)}
        stats["sprites"].append(st)
        print(name, "crown", crown, "canvas", gc, st["hsv"])
    with open(os.path.join(OUT, "m4-reed-prep-stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print("written", OUT)


if __name__ == "__main__":
    main()
