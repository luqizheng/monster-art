# -*- coding: utf-8 -*-
"""p2y 水面材质：可无缝平铺的程序化水纹细节贴图（PROPOSED）。

背景：当前水面是 stitch.gdshader 里的纯色（浅/深按 water_mask.g 插值）+ 一条极弱正弦波动，读作「塑料带」，
无波纹、无高光。demo 河面实测（水面像素 59184 个）：平均 RGB (0.335, 0.441, 0.481)，亮度 p5 0.31 → p50 0.426 → p95 0.49；
放大看是平静的蓝灰渐变、贴岸略暗、有零星极淡的柔和亮斑——不是焦散网、不是细线。
第一版（细脊状 caustic 线 + 高频亮点）实测像「电路板纹路」，弃用；改为本版的宽缓柔和版。

生成 256×256 RGBA（RGB 三通道各司其职；随机整数波矢平面波叠加 = 天然周期，无缝平铺）：
  R = 柔和低频起伏（波数 3–12 / 256px，blur 1.2）
  G = 宽缓水光斑（脊状 4–10 波数后重度 blur 4，成大块柔和亮区）
  B = 稀疏柔和亮点（180 个随机点，高斯 blur 1.7 → 小亮斑）
输出到 p2y harness 的 textures/，附 meta 与 RGB 可视化预览。

用法：python harness/m8_water_detail.py
"""
import json
import os
import numpy as np
from PIL import Image

DEST = r"D:\kudi-godot\map-pilot05-p2y-m8-harness\textures"
SIZE = 256
rng = np.random.default_rng(20261217)


def waves(n, fmin, fmax, size=SIZE, seed_rng=None):
    r = seed_rng or rng
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32) / size
    acc = np.zeros((size, size), np.float32)
    for _ in range(n):
        kx = int(round(r.uniform(fmin, fmax))) * (1 if r.random() < 0.5 else -1)
        ky = int(round(r.uniform(fmin, fmax))) * (1 if r.random() < 0.5 else -1)
        if kx == 0 and ky == 0:
            kx = 1
        acc += np.sin(2.0 * np.pi * (kx * xs + ky * ys) + r.uniform(0, 2 * np.pi))
    acc /= np.abs(acc).max()
    return acc


def norm01(a):
    return (a - a.min()) / max(float(a.max() - a.min()), 1e-6)


def blur(a, sigma):
    r = max(1, int(round(sigma * 3)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2 * sigma * sigma)); k /= k.sum()
    p = np.pad(a, ((0, 0), (r, r)), mode="wrap")
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * p[:, i:i + a.shape[1]]
    p = np.pad(out, ((r, r), (0, 0)), mode="wrap")
    out2 = np.zeros_like(a)
    for i, w in enumerate(k):
        out2 += w * p[i:i + a.shape[0], :]
    return out2


def main():
    # R：柔和起伏（低频、宽缓）
    n1 = waves(14, 3, 8)
    R = norm01(0.8 * n1 + 0.2 * waves(12, 7, 12))
    R = norm01(blur(R, 1.2))
    # G：宽缓水光斑（脊状后重度模糊 → 大块柔和亮区）
    n2 = waves(16, 4, 10)
    ridge = 1.0 - np.abs(n2)
    G = norm01(blur(norm01(ridge * ridge), 4.0))
    # B：稀疏柔和碎亮斑
    sp = np.zeros((SIZE, SIZE), np.float32)
    n = 180
    xs = rng.integers(0, SIZE, n); ys = rng.integers(0, SIZE, n)
    np.add.at(sp, (ys, xs), rng.uniform(0.6, 1.0, n).astype(np.float32))
    B = blur(sp, 1.7)
    B = np.clip(B / max(float(B.max()), 1e-6) * 1.25, 0.0, 1.0)
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[..., 0] = (R * 255).astype(np.uint8)
    out[..., 1] = (G * 255).astype(np.uint8)
    out[..., 2] = (B * 255).astype(np.uint8)
    out[..., 3] = 255
    Image.fromarray(out, "RGBA").save(os.path.join(DEST, "water_detail.png"))
    json.dump({"file": "water_detail.png", "size": SIZE,
               "channels": {"R": "soft low-freq ripple (waves 3-12/256, blur 1.2)",
                            "G": "broad soft sheen patches (ridged waves 4-10, blur 4)",
                            "B": "sparse soft glints (180 dots, blur 1.7)"},
               "seamless": "integer wave-vector plane waves (period = size) + wrap-mode blur",
               "stats": {"R_mean": round(float(R.mean()), 3), "G_mean": round(float(G.mean()), 3),
                         "G_p95": round(float(np.percentile(G, 95)), 3),
                         "B_mean": round(float(B.mean()), 4), "B_max": round(float(B.max()), 3),
                         "glint_px_gt_0.25": int((B > 0.25).sum())}},
              open(os.path.join(DEST, "water_detail-meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    prev = Image.fromarray(out[..., :3], "RGB").resize((SIZE * 2, SIZE * 2), Image.NEAREST)
    prev.save(os.path.join(DEST, "water_detail_preview.png"))
    print("saved R mean %.3f G mean %.3f G p95 %.3f B mean %.4f glint_px %d" % (
        R.mean(), G.mean(), np.percentile(G, 95), B.mean(), int((B > 0.25).sum())))


if __name__ == "__main__":
    main()