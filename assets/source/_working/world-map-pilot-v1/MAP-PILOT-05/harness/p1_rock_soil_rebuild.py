# -*- coding: utf-8 -*-
"""P1b 裸岩 / 裸土 细节层比例修订（CANDIDATE）。

背景：max zoom-in（1 世界 px = 1 屏幕 px）下，旧 M3 裸岩与 T1 裸土细节层是 1024² @ tile 2048 世界 px
（1 texel = 2 世界 px），碎石/土块在屏幕上被放大 2×；按 P1 草地同口径改为 2048² @ tile 2048
（1 texel = 1 世界 px），特征尺度减半。直接用同色板校正在 2048² 源上输出，不再降采样。

色板参数与 m3_rock_prep.py（H 38 / S 0.12 / V 0.45±0.11）和 t1_soil_prep.py（H 30 / S 0.42 / V 0.42±0.06）一致；
底图保持不变。输出：
  M3-ROCK/validation/rock-rock_ground_02-detail-2048-candidate.png
  T1-TRANSITION/validation/soil-farm_soil-detail-2048-candidate.png
  validation/godot/p1-rock-soil/p1-rock-soil-rebuild-stats.json
"""
import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_PS = ROOT / "validation" / "godot" / "p1-rock-soil"
OUT_PS.mkdir(parents=True, exist_ok=True)


def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=-1); mn = a.min(axis=-1); d = mx - mn
    h = np.zeros_like(mx); m = d > 1e-12
    rm = m & (mx == r); gm = m & (mx == g) & ~rm; bm = m & (mx == b) & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / d[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / d[bm]) + 4.0
    h = h / 6.0
    s = np.where(mx > 1e-12, d / np.maximum(mx, 1e-12), 0.0)
    return np.stack([h, s, mx], axis=-1)


def hsv_to_rgb(hsv):
    h = (hsv[..., 0] % 1.0) * 6.0
    s = np.clip(hsv[..., 1], 0.0, 1.0); v = np.clip(hsv[..., 2], 0.0, 1.0)
    i = np.floor(h).astype(np.int32) % 6; f = h - np.floor(h)
    p = v * (1.0 - s); q = v * (1.0 - s * f); t = v * (1.0 - s * (1.0 - f))
    r = np.choose(i, [v, q, p, p, t, v]); g = np.choose(i, [t, v, v, q, p, p]); b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def gauss(img, r, wrap=True):
    rad = int(np.ceil(r * 3))
    x = np.arange(-rad, rad + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2.0 * r * r)); k /= k.sum()
    a = img.astype(np.float32)
    if wrap:
        a = np.pad(a, ((rad, rad), (rad, rad)), mode="wrap")
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, a)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, out)
    if wrap:
        out = out[rad:-rad, rad:-rad]
    return out.astype(np.float32)


def seam(arr):
    a = arr.astype(np.float64)
    col = a.mean(axis=0); row = a.mean(axis=1)
    vs = np.abs(col[0] - col[-1]).mean(); hs = np.abs(row[0] - row[-1]).mean()
    vi = np.abs(np.diff(col[24:-24], axis=0)).mean(); hi = np.abs(np.diff(row[24:-24], axis=0)).mean()
    wx = np.abs(a[:, 0] - a[:, -1]).mean(); ix = np.abs(np.diff(a, axis=1)).mean()
    wy = np.abs(a[0, :] - a[-1, :]).mean(); iy = np.abs(np.diff(a, axis=0)).mean()
    return {"seamLR_ratio": round(float(vs / vi), 4), "seamTB_ratio": round(float(hs / hi), 4),
            "wrap_x_p95": round(float(np.percentile(np.abs(a[:, 0] - a[:, -1]).mean(axis=1), 95)), 3),
            "interior_x_p95": round(float(np.percentile(np.abs(np.diff(a, axis=1)).mean(axis=2), 95)), 3),
            "wx_ix_ratio": round(float(wx / ix), 3), "wy_iy_ratio": round(float(wy / iy), 3)}


def metrics(rgb, name):
    a = rgb.astype(np.float32) / 255.0
    l = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    hp1 = l - gauss(l, 1.0); hp2 = l - gauss(l, 2.0); lp = gauss(l, 8.0)
    gx = np.abs(np.diff(l, axis=1)).mean(); gy = np.abs(np.diff(l, axis=0)).mean()
    return {"name": name, "luma_mean": round(float(l.mean()), 4), "luma_sd": round(float(l.std()), 4),
            "HP_s1_sd": round(float(hp1.std()), 4), "HP_s2_sd": round(float(hp2.std()), 4),
            "LP_s8_sd": round(float(lp.std()), 4), "grad_ratio_gy_gx": round(float(gy / gx), 3)}


def grade(src, h_t, s_t, v_mean_t, v_sd_t, seed):
    arr = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    hsv = rgb_to_hsv(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    h = (h + (h_t - np.median(h) * 360.0) / 360.0) % 1.0
    s = np.clip(s * (s_t / max(float(np.median(s)), 1e-6)), 0.0, 1.0)
    v = np.clip((v - float(v.mean())) * (v_sd_t / max(float(st.pstdev(v.flatten())), 1e-6)) + v_mean_t, 0.0, 1.0)
    return (np.clip(hsv_to_rgb(np.stack([h, s, v], axis=-1)), 0, 1) * 255.0).round().astype(np.uint8)


def make_seamless(arr, margin=128):
    """边缘羽化无缝化：与原图平移半幅副本在四边 margin 内按 smoothstep 混合。
    仅改边缘 margin 像素；四边落到平移副本内部 → wrap 跨缝连续。"""
    a = arr.astype(np.float32)
    h, w = a.shape[:2]
    rolled = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)
    yy = np.arange(h, dtype=np.float32); xx = np.arange(w, dtype=np.float32)
    dy = np.minimum(yy, h - 1 - yy); dx = np.minimum(xx, w - 1 - xx)
    ey = np.clip(dy / float(margin), 0.0, 1.0); ex = np.clip(dx / float(margin), 0.0, 1.0)
    ey = ey * ey * (3.0 - 2.0 * ey); ex = ex * ex * (3.0 - 2.0 * ex)
    m = (ey[:, None] * ex[None, :])[..., None]  # 中心 1（原图），边缘 0（平移副本）
    out = a * m + rolled * (1.0 - m)
    return np.clip(out.round(), 0, 255).astype(np.uint8)


def fix_seam_if_needed(det, seed, use_blend=False):
    m = seam(det)
    if m["wx_ix_ratio"] > 1.0 or m["wy_iy_ratio"] > 1.0 or m["seamLR_ratio"] > 0.6 or m["seamTB_ratio"] > 0.6:
        a = det.astype(np.float64)
        col = a.mean(axis=0); dcol = col[0] - col[-1]
        a = a + np.linspace(-0.5, 0.5, a.shape[1])[None, :, None] * dcol[None, None, :]
        row = a.mean(axis=1); drow = row[0] - row[-1]
        a = a + np.linspace(-0.5, 0.5, a.shape[0])[:, None, None] * drow[None, None, :]
        rng = np.random.default_rng(seed)
        noise = rng.uniform(-0.5, 0.5, a.shape)
        out = np.clip((a + noise * 0.5).round(), 0, 255).astype(np.uint8)
        return out, m, True
    return det, m, False


def wrap_down(arr, target=1024, pad=128):
    """周期 wrap-pad Lanczos 2048→target（同 M3 旧法，避免边界失真）。"""
    factor = 2048 // target
    p = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode="wrap")
    big = Image.fromarray(p).resize(((2048 + 2 * pad) // factor, (2048 + 2 * pad) // factor), Image.LANCZOS)
    return np.asarray(big)[pad // factor:pad // factor + target, pad // factor:pad // factor + target]


def main():
    cols = colorsys  # noqa
    rep = {"schema": "p1-rock-soil-rebuild-stats-v3", "status": "CANDIDATE",
           "note": "rock 2048² @ tile 2048 (1 texel=1 world px); soil P1e 512-v3 @ tile 512 (1 texel=1 world px, 土块世界尺度对齐草地细颗粒口径再减半)"}
    jobs = [
        ("rock", ROOT / "M3-ROCK" / "downloads" / "polyhaven-rock_ground_02-diff-2k.jpg",
         ROOT / "M3-ROCK" / "validation" / "rock-rock_ground_02-detail-1024-candidate.png",
         ROOT / "M3-ROCK" / "validation" / "rock-rock_ground_02-detail-2048-candidate.png",
         38.0, 0.12, 0.45, 0.11, 20261219, 2048),
        ("soil", ROOT / "M1-SOURCE-LIB" / "downloads" / "polyhaven-farm_soil-diff-2k.jpg",
         ROOT / "T1-TRANSITION" / "validation" / "soil-farm_soil-detail-1024-candidate.png",
         ROOT / "T1-TRANSITION" / "validation" / "soil-farm_soil-detail-512-v3-candidate.png",
         30.0, 0.42, 0.42, 0.06, 20261218, 512),
    ]
    for name, src, oldp, outp, h_t, s_t, v_m, v_sd, seed, out_res in jobs:
        det = grade(src, h_t, s_t, v_m, v_sd, seed)
        blend = False
        if name == "rock":
            # 岩面像素级 wrap 差为内部 1.2×（缩放后 zoom0.5 可见 tile 边界），先羽化无缝化再评缝
            det = make_seamless(det, margin=128)
            blend = True
        if out_res < 2048:
            det = wrap_down(det, out_res, pad=128)
        det2, seam_before, ramped = fix_seam_if_needed(det, seed)
        Image.fromarray(det2).save(outp)
        old = np.asarray(Image.open(oldp).convert("RGB"))
        rep[name] = {"source": src.name, "old_detail_1024": metrics(old, f"{name}_old_1024"),
                     "new_detail": metrics(det2, f"{name}_new_{out_res}"),
                     "seam_source_2048": seam_before, "seam_fixed": seam(det2),
                     "edge_feather_blend_margin_px": 128 if blend else 0, "dc_ramp_applied": ramped,
                     "out": str(outp.name), "size": [int(det2.shape[1]), int(det2.shape[0])],
                     "tile_world_px": out_res}
        print(name, "blend=", blend, "ramped=", ramped, rep[name]["seam_source_2048"], rep[name]["seam_fixed"])
    (OUT_PS / "p1-rock-soil-rebuild-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()