"""M7 世界地图拼接预览 — 草地 / 裸土 / 裸岩 三地形 one-hot 分区 mask + 离线合成（CANDIDATE）。

坐标 = 底图 2048×1152（世界 4096×2304 的 0.5×；1 底图像素 = 2 世界 px）。
分区（确定性，PROPOSED 参数）：
  - 裸岩：右上主丘陵（椭圆 + 边界 fBm 扰动）+ 左下小露头；
  - 裸土：中下湿地/裸地斑块（椭圆）+ 右上裸岩外缘过渡带前的裸土带；
  - 草地：其余区域（= 1 - soil - rock）。
各分区为软边（半带宽 26 底图 px ≈ 52 世界 px，全带宽 ≈ 104 世界 px，局部由噪声调制 18–48 底图 px）。
mask 编码为逐标签 one-hot：R = 草地，G = 裸土，B = 裸岩（探针 J 结论）。
合成：每类各自 detail-on-base（detail 周期 1024 底图 px = 2048 世界 px），再按 mask 加权求和。
输出：M7-STITCH/validation/stitch-onehot-2048x1152.png、stitch-offline-composite-2048x1152.png、
      stitch-offline-preview-1942x1214.png（对齐 demo 图取景）、stitch-stats.json。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M7-STITCH" / "validation"
OUT.mkdir(parents=True, exist_ok=True)
M1 = ROOT / "M1-SOURCE-LIB" / "validation"
T1 = ROOT / "T1-TRANSITION" / "validation"
M3 = ROOT / "M3-ROCK" / "validation"

W, H = 2048, 1152
SEED = 20261220


def smooth_noise_2d(rng, gw, gh, w, h):
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blob(ys, xs, cx, cy, rx, ry, warp, half_w):
    """椭圆 SDF（近似）→ 软 mask：内部 1，外部 0。half_w 为半带宽（底图 px）。"""
    q = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)
    f = (1.0 - q) * min(rx, ry) + warp  # >0 在内部（单位近似 px）
    return smoothstep(0.5 + f / (2.0 * half_w))


def main():
    rng = np.random.default_rng(SEED)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    warp1 = 34.0 * (0.6 * smooth_noise_2d(rng, 16, 9, W, H) + 0.4 * smooth_noise_2d(rng, 30, 17, W, H))
    warp2 = 30.0 * (0.6 * smooth_noise_2d(rng, 18, 10, W, H) + 0.4 * smooth_noise_2d(rng, 34, 19, W, H))
    hw_r = np.clip(26.0 * np.exp(0.3 * smooth_noise_2d(rng, 12, 7, W, H)), 16.0, 44.0)
    hw_s = np.clip(24.0 * np.exp(0.3 * smooth_noise_2d(rng, 12, 7, W, H)), 16.0, 40.0)

    # 裸岩：右上主丘陵 + 左下小露头
    rock = np.maximum(
        blob(ys, xs, 0.74 * W, 0.28 * H, 0.20 * W, 0.20 * H, warp1, hw_r),
        blob(ys, xs, 0.14 * W, 0.83 * H, 0.10 * W, 0.11 * H, warp2, hw_r),
    )
    # 裸土：中下斑块 + 主丘陵南麓裸土带
    soil_raw = np.maximum(
        blob(ys, xs, 0.38 * W, 0.69 * H, 0.13 * W, 0.12 * H, warp2, hw_s),
        blob(ys, xs, 0.66 * W, 0.47 * H, 0.10 * W, 0.055 * H, warp1, hw_s),
    )
    soil = soil_raw * (1.0 - rock)
    grass = np.clip(1.0 - rock - soil, 0.0, 1.0)
    wsum = grass + soil + rock
    grass, soil, rock = grass / wsum, soil / wsum, rock / wsum
    # 过渡带：非主导标签占比
    onehot = np.stack([grass, soil, rock], axis=-1)
    o8 = np.round(onehot * 255.0).clip(0, 255).astype(np.uint8)
    Image.fromarray(o8).save(OUT / "stitch-onehot-2048x1152.png")

    # 离线合成：三地形 detail-on-base
    def comp(bf, df):
        b = bf.astype(np.float32)
        lb = luma(b) / 255.0
        mean_l = float(lb.mean())
        ys_i = np.arange(H) % 1024
        xs_i = np.arange(W) % 1024
        tiled = df.astype(np.float32)[ys_i][:, xs_i]
        return np.clip(tiled * (lb / mean_l)[..., None], 0, 255)

    g_base = np.asarray(Image.open(M1 / "grass-base-lowfreq-2048x1152-candidate.png").convert("RGB"))
    g_det = np.asarray(Image.open(M1 / "grass-surfacecurve-clean-seamless-1024-v2.png").convert("RGB"))
    s_base = np.asarray(Image.open(T1 / "soil-base-lowfreq-2048x1152-candidate.png").convert("RGB"))
    s_det = np.asarray(Image.open(T1 / "soil-farm_soil-detail-1024-candidate.png").convert("RGB"))
    r_base = np.asarray(Image.open(M3 / "rock-base-lowfreq-2048x1152-candidate.png").convert("RGB"))
    r_det = np.asarray(Image.open(M3 / "rock-rock_ground_02-detail-1024-candidate.png").convert("RGB"))
    cg, cs, cr = comp(g_base, g_det), comp(s_base, s_det), comp(r_base, r_det)
    final = cg * grass[..., None] + cs * soil[..., None] + cr * rock[..., None]
    final8 = final.round().clip(0, 255).astype(np.uint8)
    Image.fromarray(final8).save(OUT / "stitch-offline-composite-2048x1152.png")
    Image.fromarray(final8).resize((1942, 1214), Image.LANCZOS).save(OUT / "stitch-offline-preview-1942x1214.png")
    Image.fromarray(final8).resize((1024, 576), Image.LANCZOS).save(OUT / "stitch-offline-preview-1024x576.png")

    # 代表点（世界坐标：底图 px * 2 - (2048,1152)），取各类别高纯度区域中心
    def centroid(weight):
        tot = float(weight.sum())
        cx = float((weight * xs).sum() / tot)
        cy = float((weight * ys).sum() / tot)
        return [int(round(cx * 2 - 2048)), int(round(cy * 2 - 1152))]

    band = (onehot > 0.02).sum(axis=-1) > 1
    fl = luma(final) / 255.0
    hh, ww = H // 32, W // 32
    lf = fl.reshape(hh, 32, ww, 32).mean(axis=(1, 3))
    rep = {
        "seed": SEED, "size": [W, H], "world_size": [4096, 2304],
        "encoding": "one-hot RGB: R=grass, G=soil, B=rock (8-bit, 归一化保证和为1)",
        "area_fraction": {"grass": round(float((grass > 0.99).mean()), 4), "soil": round(float((soil > 0.99).mean()), 4),
                          "rock": round(float((rock > 0.99).mean()), 4), "transition_band(any>0.02 & >1 label)": round(float(band.mean()), 4)},
        "band_halfwidth_base_px": {"min": round(float(hw_r.min()), 1), "max": round(float(hw_r.max()), 1)},
        "centroids_world_xy": {"grass": centroid(grass), "soil": centroid(soil), "rock": centroid(rock)},
        "composite": {"luma_mean": round(float(fl.mean()), 4), "luma_sd": round(float(fl.std()), 4),
                      "lowfreq_luma_sd_32x18": round(float(lf.std()), 4),
                      "mean_rgb": [round(float(final[..., i].mean()), 1) for i in range(3)]},
        "note": "CANDIDATE 原型拼图；分区几何/带宽/位置为 PROPOSED 占位，含全部三套候选材质的已知 OPEN 项（许可、色板、风格口径）。",
    }
    (OUT / "stitch-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()