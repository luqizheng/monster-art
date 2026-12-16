# -*- coding: utf-8 -*-
"""P1 草地材质修订（CANDIDATE）：修「草像芦苇丛/比例不对」。

问题（对照 demo 原生 1:1，见 2026-12-16 诊断）：
  - 细节层竖向笔触方向性过强（梯度比 gy/gx = 0.47 vs demo 1.12–1.21）；
  - 笔触相对树冠过长（3–4 px 宽 × 12–24 px 长，树冠仅 56 px）；
  - 低频明暗起伏不足（LP σ8 sd 0.070 vs demo 0.10–0.16）、整体偏亮（luma 0.575 vs 0.48–0.54）、偏艳（S 0.55）。

做法（确定性，seed 20261223）：
  1) 尺度：512 无缝源铺 2×2 → 周期 wrap 放大 2× 得 2048 细节场（1 源 px = 2 世界 px，笔触为原版一半）；
     另作更细一层（源铺 4×4 → 2048，1 源 px = 1 世界 px），按 0.75 / 0.25 混合，保留细颗粒；
  2) 去方向性：每个尺度场与其 90°/180°/270° 旋转副本按周期平滑权重（1–3 周期/全幅的正弦叠加 + softmax）混合，
     旋转副本仍周期无缝 → 混合结果无缝且各向同性；同幅内方向随位置变化，也打破 1024 内的重复感；
  3) 对比：luma 高通（σ=4）乘 K_CONTRAST 后回接，压掉长笔触的强明暗；
  4) 调色（HSV）：H 62→70、S→0.50、亮度压到 luma 0.52；
  5) 低频底图重做：4×2/8×5/16×9/32×18 四倍频、V 0.56 ± 0.17，起伏幅度约为原版 1.7 倍。
输出（M1-SOURCE-LIB/validation/）：
  grass-p1-detail-2048-candidate.png、grass-p1-base-lowfreq-2048x1152-candidate.png、
  grass-p1-offline-preview-1024x576.png、grass-p1-rebuild-stats.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
VAL = ROOT / "M1-SOURCE-LIB" / "validation"
SRC = VAL / "grass-surfacecurve-clean-seamless-512.png"
OUT_DETAIL = VAL / "grass-p1-detail-2048-candidate.png"
OUT_BASE = VAL / "grass-p1-base-lowfreq-2048x1152-candidate.png"
OUT_PREV = VAL / "grass-p1-offline-preview-1024x576.png"
OUT_STATS = VAL / "grass-p1-rebuild-stats.json"
SEED = 20261223
N = 2048
K_CONTRAST = 1.25      # 高频对比保留系数
W_COARSE = 0.58        # 2 world px / source px 层权重（中尺度草簇）
W_FINE = 0.22          # 1 world px / source px 层权重（细颗粒）
W_TUFT = 0.20          # 4 world px / source px 层权重（草墩/簇团，已去方向性）
TARGET_LUMA = 0.445
TARGET_S = 0.465
TARGET_H_SHIFT = +8.0


def gaussian(img: np.ndarray, r: float, wrap: bool = False) -> np.ndarray:
    rad = int(np.ceil(r * 3))
    x = np.arange(-rad, rad + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2.0 * r * r)); k /= k.sum()
    a = img.astype(np.float32)
    if wrap:
        # 周期边界：先 wrap-pad 再卷积，避免边缘被 0 拉低造成可见接缝线
        a = np.pad(a, ((rad, rad), (rad, rad)), mode="wrap")
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, a)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, out)
    if wrap:
        out = out[rad:-rad, rad:-rad]
    return out.astype(np.float32)


def periodic_resize(tile: np.ndarray, target: int) -> np.ndarray:
    """把周期方图用 wrap-pad 后 Lanczos 重采样到 target×target，保证周期无缝。"""
    h, w = tile.shape[:2]
    if h == target:
        return tile.astype(np.float32)
    factor = target / float(h)
    pad = int(np.ceil(32 * factor / max(factor, 1.0))) + 8
    pad_src = max(8, int(np.ceil(32 / factor)))
    a = np.pad(tile, ((pad_src, pad_src), (pad_src, pad_src), (0, 0)), mode="wrap")
    big = Image.fromarray(a.astype(np.uint8)).resize((int(round(a.shape[1] * factor)), int(round(a.shape[0] * factor))), Image.LANCZOS)
    b = np.asarray(big, dtype=np.float32)
    off = int(round(pad_src * factor))
    return b[off:off + target, off:off + target]


def periodic_weights(rng: np.random.Generator, n: int, n_layers: int = 8) -> list:
    """周期平滑正权重（1–3 周期/全幅的正弦叠加 + softmax）。"""
    yy, xx = np.meshgrid(np.arange(n, dtype=np.float32) / n, np.arange(n, dtype=np.float32) / n, indexing="ij")
    outs = []
    for _ in range(n_layers):
        s = np.zeros((n, n), dtype=np.float32)
        for _ in range(5):
            kx, ky = rng.integers(2, 6), rng.integers(2, 6)
            ph = rng.uniform(0, 2 * np.pi)
            amp = rng.uniform(0.4, 1.0)
            s += amp * np.cos(2 * np.pi * (kx * xx + ky * yy) + ph)
        outs.append(s)
    st = np.stack(outs, axis=0)
    st = st - st.max(axis=0, keepdims=True)
    e = np.exp(st * 1.1)
    return list(e / e.sum(axis=0, keepdims=True))


def de_directional(field: np.ndarray, ws: list) -> np.ndarray:
    acc = np.zeros_like(field, dtype=np.float32)
    cur = field
    for k in range(4):
        acc += ws[2 * k][..., None] * cur
        acc += ws[2 * k + 1][..., None] * np.fliplr(cur)
        cur = np.rot90(cur, 1)  # 逆时针 90°
    return acc


def seam_metrics(arr: np.ndarray) -> dict:
    a = arr.astype(np.float64)
    col = a.mean(axis=0); row = a.mean(axis=1)
    vs = np.abs(col[0] - col[-1]).mean(); hs = np.abs(row[0] - row[-1]).mean()
    vi = np.abs(np.diff(col[24:-24], axis=0)).mean(); hi = np.abs(np.diff(row[24:-24], axis=0)).mean()
    return {"seamLR_ratio": round(float(vs / max(vi, 1e-9)), 4), "seamTB_ratio": round(float(hs / max(hi, 1e-9)), 4)}


def rgb2hsv(rgb: np.ndarray):
    v = rgb.max(-1); mn = rgb.min(-1); d = v - mn
    s = np.where(v > 1e-6, d / np.maximum(v, 1e-6), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(v); nz = d > 1e-6
    rm = nz & (v == r); gm = nz & (v == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6
    h[gm] = (b[gm] - r[gm]) / d[gm] + 2
    h[bm] = (r[bm] - g[bm]) / d[bm] + 4
    return (h * 60.0) % 360.0, s, v


def hsv2rgb(h, s, v):
    h6 = (h % 360.0) / 60.0
    i = np.floor(h6).astype(int) % 6
    f = h6 - np.floor(h6)
    p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def luma(a: np.ndarray) -> np.ndarray:
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def tex_metrics(img: np.ndarray, name: str) -> dict:
    a = img.astype(np.float32) / 255.0
    l = luma(a)
    gx = np.abs(np.diff(l, axis=1)).mean(); gy = np.abs(np.diff(l, axis=0)).mean()
    lp = gaussian(l, 8.0); hp1 = l - gaussian(l, 1.0); hp2 = l - gaussian(l, 2.0)
    h, s, v = rgb2hsv(a)
    return {"name": name, "luma_mean": round(float(l.mean()), 4), "luma_sd": round(float(l.std()), 4),
            "HP_s1_sd": round(float(hp1.std()), 4), "HP_s2_sd": round(float(hp2.std()), 4), "LP_s8_sd": round(float(lp.std()), 4),
            "grad_ratio_gy_gx": round(float(gy / max(gx, 1e-6)), 3), "H": round(float(h.mean()), 1), "S": round(float(s.mean()), 3), "V": round(float(v.mean()), 3),
            "rgb_mean": [round(float(a[..., i].mean() * 255), 1) for i in range(3)]}


def main() -> None:
    rng = np.random.default_rng(SEED)
    src = np.asarray(Image.open(SRC).convert("RGB"), dtype=np.float32)
    rep = {"schema": "grass-p1-rebuild-stats-v1", "status": "CANDIDATE", "seed": SEED,
           "source": SRC.name, "params": {"K_CONTRAST": K_CONTRAST, "W_COARSE": W_COARSE, "W_FINE": W_FINE, "W_TUFT": W_TUFT,
                                          "TARGET_LUMA": TARGET_LUMA, "TARGET_S": TARGET_S, "TARGET_H_SHIFT": TARGET_H_SHIFT}}

    # 1) 两层尺度场（周期无缝）
    tile2 = np.tile(src, (2, 2, 1))            # 1024 → 2048：1 源 px = 2 世界 px
    field_c = periodic_resize(tile2, N)
    tile4 = np.tile(src, (4, 4, 1))            # 2048：1 源 px = 1 世界 px
    field_f = periodic_resize(tile4, N)
    tile1 = periodic_resize(src, N)            # 2048：1 源 px = 4 世界 px（草墩/簇团尺度）
    # 2) 各自去方向性（独立权重）
    iso_c = de_directional(field_c, periodic_weights(rng, N))
    iso_f = de_directional(field_f, periodic_weights(rng, N))
    iso_t = de_directional(tile1, periodic_weights(rng, N))
    T = W_COARSE * iso_c + W_FINE * iso_f + W_TUFT * iso_t
    rep["after_iso_mix"] = tex_metrics(T, "after_iso_mix")

    # 3) 高频对比
    l = luma(T)
    llow = gaussian(l, 4.0, wrap=True)
    lnew = llow + K_CONTRAST * (l - llow)
    T = np.clip(T * (lnew / np.maximum(l, 1e-3))[..., None], 0, 255)
    rep["after_contrast"] = tex_metrics(T, "after_contrast")

    # 4) 调色 HSV
    Tn = T / 255.0
    h, s, v = rgb2hsv(Tn)
    h = (h + TARGET_H_SHIFT) % 360.0
    s = np.clip(s * (TARGET_S / max(float(s.mean()), 1e-6)), 0.0, 1.0)
    # 先以 V=当前值算 luma，再线性缩放到目标 luma
    rgb0 = hsv2rgb(h, s, v)
    cur_l = float(luma(rgb0).mean())
    v = np.clip(v * (TARGET_LUMA / max(cur_l, 1e-6)), 0.0, 1.0)
    rgb = np.clip(np.round(hsv2rgb(h, s, v) * 255.0), 0, 255).astype(np.uint8)
    rep["after_grade"] = tex_metrics(rgb.astype(np.float32), "after_grade")
    rep["detail_seam"] = seam_metrics(rgb.astype(np.float32))
    Image.fromarray(rgb).save(OUT_DETAIL)

    # 5) 低频底图重做
    W, H = 2048, 1152
    def smooth_noise(gw, gh):
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        n = np.array(Image.fromarray(g, mode="F").resize((W, H), Image.BICUBIC), dtype=np.float32, copy=True)
        n -= n.mean(); return n / max(float(n.std()), 1e-6)
    n = 0.50 * smooth_noise(4, 2) + 0.28 * smooth_noise(8, 5) + 0.15 * smooth_noise(16, 9) + 0.07 * smooth_noise(32, 18)
    n -= n.mean(); n /= n.std()
    hnoise = smooth_noise(8, 5); snoise = smooth_noise(8, 5)
    vv = np.clip(0.545 + 0.175 * n, 0.22, 0.90)
    ss = np.clip(0.42 + 0.03 * snoise, 0.30, 0.55)
    hh = np.mod(70.0 + 2.5 * hnoise, 360.0)
    rgb_bf = hsv2rgb(hh, ss, vv)
    lpre = rgb_bf[..., 0] * 0.299 + rgb_bf[..., 1] * 0.587 + rgb_bf[..., 2] * 0.114
    rgb_bf = np.clip(rgb_bf * (0.445 / max(float(lpre.mean()), 1e-6)), 0.0, 1.0)
    clip_frac = float((rgb_bf >= 0.999).mean())
    rgb_base = np.round(rgb_bf * 255.0).astype(np.uint8)
    Image.fromarray(rgb_base).save(OUT_BASE)
    base_f = rgb_base.astype(np.float32)
    lb = luma(base_f) / 255.0
    rep["base"] = {"size": [W, H], "luma_mean": round(float(lb.mean()), 4), "luma_sd": round(float(lb.std()), 4), "rel_sd": round(float(lb.std() / lb.mean()), 4), "clip_frac": round(clip_frac, 5)}

    # 6) 离线引擎等价预览（zoom 1.0，中心 0，1024×576）：detail(w/tile) * luma(base)/mean(base)，tile=2048
    det = rgb.astype(np.float32) / 255.0
    mean_b = float(lb.mean())
    xs = (np.arange(1024) - 512) % N; ys = (np.arange(576) - 288) % N
    d_crop = det[np.ix_(ys, xs)]
    bx = np.arange(512, 1536); by = np.arange(288, 864)
    b_crop = (lb[by][:, bx] / mean_b)[..., None]
    col = np.clip(d_crop * b_crop, 0, 1)
    Image.fromarray(np.round(col * 255).astype(np.uint8)).save(OUT_PREV)
    rep["offline_preview_z1.0"] = tex_metrics(col * 255.0, "offline_preview_1024x576")

    OUT_STATS.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()





