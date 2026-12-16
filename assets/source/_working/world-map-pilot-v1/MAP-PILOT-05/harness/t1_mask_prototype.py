"""T1 过渡样板（草地 ↔ 裸土）程序化分区 mask 原型（确定性，CANDIDATE）。

角色：替代探针 E/F 的直线/正弦占位边界。坐标 = 底图 2048×1152（世界 4096×2304 的 0.5×）。
几何：
  - 边界曲线 y_b(x) = 0.56H + 低频起伏（1D 噪声，2 个控制频段）；
  - 2D 噪声扰动（fBm 14×8 + 28×16）把边界打散为自然边缘；
  - 带宽 w(x) 局部变化（1D 噪声指数调制）：全带宽 2w ≈ 40~90 底图像素 = 80~180 世界像素；
  - mask = smoothstep(0.5 + d/(2w))，0 = 草地(A)，1 = 裸土(B)。
输出：T1-TRANSITION/validation/t1-mask-2048x1152.png（RGB 三通道同值，供 sampler .r 读取）+ mask 统计 json。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "T1-TRANSITION" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 2048, 1152
SEED = 20261218


def smooth_noise_2d(rng: np.random.Generator, gw: int, gh: int, w: int, h: int) -> np.ndarray:
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def smooth_noise_1d(rng: np.random.Generator, ctrl: int, w: int) -> np.ndarray:
    g = rng.standard_normal((1, ctrl)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, 1), Image.BICUBIC), dtype=np.float32, copy=True)[0]
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def main() -> None:
    rng = np.random.default_rng(SEED)
    xs = np.arange(W, dtype=np.float32)
    ys = np.arange(H, dtype=np.float32)

    yb = 0.56 * H + 70.0 * smooth_noise_1d(rng, 5, W) + 22.0 * smooth_noise_1d(rng, 17, W)
    warp = 26.0 * (0.6 * smooth_noise_2d(rng, 14, 8, W, H) + 0.4 * smooth_noise_2d(rng, 28, 16, W, H)) / np.sqrt(0.6**2 + 0.4**2)
    w = 30.0 * np.exp(0.35 * smooth_noise_1d(rng, 9, W))
    w = np.clip(w, 18.0, 52.0)

    d = (ys[:, None] - yb[None, :]) + warp
    t = np.clip(0.5 + d / (2.0 * w[None, :]), 0.0, 1.0)
    m = t * t * (3.0 - 2.0 * t)

    m8 = np.round(m * 255.0).clip(0, 255).astype(np.uint8)
    rgb = np.stack([m8, m8, m8], axis=-1)
    Image.fromarray(rgb).save(OUT / "t1-mask-2048x1152.png")

    band = (m > 0.01) & (m < 0.99)
    rep = {
        "seed": SEED, "size": [W, H],
        "world_scale": "底图 1px = 世界 2px（世界 4096×2304）",
        "boundary_y_px_range": [round(float(yb.min()), 1), round(float(yb.max()), 1)],
        "band_halfwidth_px": {"min": round(float(w.min()), 1), "mean": round(float(w.mean()), 1), "max": round(float(w.max()), 1)},
        "band_fullwidth_world_px_approx": [round(float(2 * w.min() * 2), 1), round(float(2 * w.max() * 2), 1)],
        "warp_sd_px": round(float(warp.std()), 2),
        "area_fraction": {
            "grass_m<0.01": round(float((m < 0.01).mean()), 4),
            "band_0.01..0.99": round(float(band.mean()), 4),
            "soil_m>0.99": round(float((m > 0.99).mean()), 4),
        },
        "note": "CANDIDATE 原型 mask；带宽/扰动/边界走向为 PROPOSED 参数，未定版。",
    }
    (OUT / "t1-mask-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()