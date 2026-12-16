"""T1 过渡样板（草地 ↔ 裸土）B 侧「裸土」材质准备（CANDIDATE 技术对照）。

输入：M1-SOURCE-LIB/downloads/polyhaven-farm_soil-diff-2k.jpg
      （Poly Haven farm_soil / Amal Kumar / CC0；2048² 写实翻耕土扫描，许可待真人/法务复核）
步骤（确定性）：
 1) 色板校正到裸土候选区间：H 30.0、S 0.42（降饱和）、V mean 0.42 / sd 0.06；
 2) Lanczos 降到 1024² → T1-TRANSITION/validation/soil-farm_soil-detail-1024-candidate.png；
 3) 程序化低频底图 2048×1152（seed 20261217；与草地底图同参数：3 倍频 6×4/12×7/24×14 权重 0.60/0.28/0.12；
    HSV H 30±3 / S 0.42±0.025 / V 0.42±0.08）→ soil-base-lowfreq-2048x1152-candidate.png；
 4) 统计写到 soil-prep-stats.json。

全部 CANDIDATE，不登记 manifest，不构成批准。
"""
from __future__ import annotations

import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "M1-SOURCE-LIB" / "downloads" / "polyhaven-farm_soil-diff-2k.jpg"
OUT = ROOT / "T1-TRANSITION" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 2048, 1152
SEED = 20261217

H_T = 30.0
S_T = 0.42
V_MEAN_T = 0.42
V_SD_T = 0.06


# ---------- 向量化 HSV（float, h∈[0,1)） ----------
def rgb_to_hsv(a: np.ndarray) -> np.ndarray:
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=-1)
    mn = a.min(axis=-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-12
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & (mx == b) & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / d[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / d[bm]) + 4.0
    h = h / 6.0
    s = np.where(mx > 1e-12, d / np.maximum(mx, 1e-12), 0.0)
    return np.stack([h, s, mx], axis=-1)


def hsv_to_rgb(hsv: np.ndarray) -> np.ndarray:
    h = (hsv[..., 0] % 1.0) * 6.0
    s = np.clip(hsv[..., 1], 0.0, 1.0)
    v = np.clip(hsv[..., 2], 0.0, 1.0)
    i = np.floor(h).astype(np.int32) % 6
    f = h - np.floor(h)
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def selftest() -> None:
    rng = np.random.default_rng(1)
    pts = rng.random((200, 3))
    ref = np.array([colorsys.rgb_to_hsv(*p) for p in pts])
    mine = rgb_to_hsv(pts)
    dh = np.abs(((mine[:, 0] - ref[:, 0] + 0.5) % 1.0) - 0.5).max()
    assert dh < 1e-9 and np.abs(mine[:, 1:] - ref[:, 1:]).max() < 1e-9, "hsv roundtrip mismatch"
    back = hsv_to_rgb(mine)
    assert np.abs(back - pts).max() < 1e-9, "hsv->rgb mismatch"


def smooth_noise(rng: np.random.Generator, gw: int, gh: int, w: int, h: int) -> np.ndarray:
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def q(v: np.ndarray) -> dict:
    s = np.sort(v.flatten())
    n = len(s)
    return {"med": round(float(s[n // 2]), 4), "sd": round(float(st.pstdev(v.flatten())), 4),
            "mean": round(float(v.mean()), 4)}


def main() -> None:
    selftest()
    arr = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32) / 255.0
    hsv = rgb_to_hsv(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    before = {"H_med_deg": round(float(np.median(h) * 360), 2), "S_med": round(float(np.median(s)), 4),
              "V": q(v)}

    # 1) 色板校正（与草地校正同型：H 平移、S 按中位增益、V 均值+标准差重标定）
    h = (h + (H_T - np.median(h) * 360.0) / 360.0) % 1.0
    s = np.clip(s * (S_T / max(float(np.median(s)), 1e-6)), 0.0, 1.0)
    v_mean = float(v.mean())
    v_sd = float(st.pstdev(v.flatten()))
    v = np.clip((v - v_mean) * (V_SD_T / max(v_sd, 1e-6)) + V_MEAN_T, 0.0, 1.0)
    graded = (np.clip(hsv_to_rgb(np.stack([h, s, v], axis=-1)), 0, 1) * 255.0).round().astype(np.uint8)
    after_hsv = rgb_to_hsv(graded.astype(np.float32) / 255.0)
    after = {"H_med_deg": round(float(np.median(after_hsv[..., 0]) * 360), 2),
             "S_med": round(float(np.median(after_hsv[..., 1])), 4),
             "V": q(after_hsv[..., 2])}

    # 2) Lanczos 1024²
    detail = Image.fromarray(graded).resize((1024, 1024), Image.LANCZOS)
    detail.save(OUT / "soil-farm_soil-detail-1024-candidate.png")

    # 3) 程序化低频底图
    rng = np.random.default_rng(SEED)
    n = (0.60 * smooth_noise(rng, 6, 4, W, H)
         + 0.28 * smooth_noise(rng, 12, 7, W, H)
         + 0.12 * smooth_noise(rng, 24, 14, W, H))
    n -= n.mean()
    n /= n.std()
    hnoise = smooth_noise(rng, 8, 5, W, H)
    snoise = smooth_noise(rng, 8, 5, W, H)
    vv = np.clip(0.42 + 0.08 * n, 0.20, 0.62)
    ss = np.clip(0.42 + 0.025 * snoise, 0.30, 0.55)
    hh = np.mod(30.0 + 3.0 * hnoise, 360.0)
    hsv8 = np.zeros((H, W, 3), dtype=np.uint8)
    hsv8[..., 0] = (np.round(hh / 360.0 * 255.0).astype(np.int32) % 256).astype(np.uint8)
    hsv8[..., 1] = np.round(ss * 255.0).clip(0, 255).astype(np.uint8)
    hsv8[..., 2] = np.round(vv * 255.0).clip(0, 255).astype(np.uint8)
    rgb = np.asarray(Image.fromarray(hsv8, mode="HSV").convert("RGB"))
    Image.fromarray(rgb).save(OUT / "soil-base-lowfreq-2048x1152-candidate.png")

    g = rgb.astype(np.float64)
    v_base = g.max(axis=2)  # HSV 的 V = max(R,G,B)
    rep = {
        "inputs": {"file": "M1-SOURCE-LIB/downloads/polyhaven-farm_soil-diff-2k.jpg", "license": "CC0 (Poly Haven, 待真人/法务复核)"},
        "grade_target": {"H_deg": H_T, "S": S_T, "V_mean": V_MEAN_T, "V_sd": V_SD_T},
        "detail_before": before,
        "detail_after": after,
        "base_lowfreq": {
            "seed": SEED, "size": [W, H],
            "octaves": {"6x4": 0.60, "12x7": 0.28, "24x14": 0.12},
            "target": {"H": 30.0, "S": 0.42, "V": 0.42, "V_sd": 0.08},
            "V_mean_px": round(float(v_base.mean() / 255.0), 4),
            "V_sd_px": round(float(v_base.std() / 255.0), 4),
            "RGB_mean": [round(float(g[..., i].mean()), 2) for i in range(3)],
        },
        "note": "CANDIDATE 技术对照；写实扫描与手绘草的风格口径差异为 OPEN（待美术）。",
    }
    (OUT / "soil-prep-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()