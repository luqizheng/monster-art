"""M1 细节层 1024 上采样接缝修正（确定性，CANDIDATE 技术对照）。

问题（见 validation/grass-surfacecurve-upscale-stats.json）：512² 无缝基线用 PIL Lanczos 直接放大到 1024² 时，
重采样核在图像边缘按 clamp 处理、不按周期 wrap，导致 1024 版 LR 缝比值升到 1.79（TB 0.13）。
做法：对 512² 源先做周期 wrap-pad（每侧 64 px）→ Lanczos 2× 放大 → 裁回中心 1024²，使重采样在边界处按周期连续；
之后对结果复核接缝；若 LR/TB 缝比值仍 > 0.8，再补一次亚 LSB 抖动 DC 斜坡（与 m1_surfacecurve_clean.py 同法）。
输出：M1-SOURCE-LIB/validation/grass-surfacecurve-clean-seamless-1024-v2.png + grass-surfacecurve-upscale-seamfix-stats.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
VAL = ROOT / "M1-SOURCE-LIB" / "validation"
SRC = VAL / "grass-surfacecurve-clean-seamless-512.png"
OUT = VAL / "grass-surfacecurve-clean-seamless-1024-v2.png"
STATS = VAL / "grass-surfacecurve-upscale-seamfix-stats.json"
PAD = 64
SEED = 20261216


def seam_metrics(arr: np.ndarray) -> dict:
    a = arr.astype(np.float64)
    col = a.mean(axis=0)
    row = a.mean(axis=1)
    vs = np.abs(col[0] - col[-1]).mean()
    hs = np.abs(row[0] - row[-1]).mean()
    vi = np.abs(np.diff(col[24:-24], axis=0)).mean()
    hi = np.abs(np.diff(row[24:-24], axis=0)).mean()
    return {
        "seamLR_abs": round(float(vs), 3), "intLR": round(float(vi), 3),
        "seamTB_abs": round(float(hs), 3), "intTB": round(float(hi), 3),
        "seamLR_ratio": round(float(vs / vi), 4) if vi > 1e-9 else None,
        "seamTB_ratio": round(float(hs / hi), 4) if hi > 1e-9 else None,
    }


def wrap_pad(a: np.ndarray, p: int) -> np.ndarray:
    return np.pad(a, ((p, p), (p, p), (0, 0)), mode="wrap")


def upscale_wrap(arr512: np.ndarray, pad: int = PAD) -> np.ndarray:
    a = wrap_pad(arr512, pad)
    big = Image.fromarray(a).resize((a.shape[1] * 2, a.shape[0] * 2), Image.LANCZOS)
    b = np.asarray(big)
    off = pad * 2
    return b[off:off + 1024, off:off + 1024]


def dc_ramp(arr: np.ndarray, seed: int = SEED) -> np.ndarray:
    """对 LR/TB 两向的 wrap 行/列均值台阶做线性斜坡 + 抖动量化（亚 LSB）。"""
    a = arr.astype(np.float64)
    H, W = a.shape[:2]
    rng = np.random.default_rng(seed)
    noise = rng.uniform(-0.5, 0.5, a.shape)
    # 横向（列均值在左右 wrap 处）
    col = a.mean(axis=0)  # (W,3)
    dcol = col[0] - col[-1]
    a = a + np.linspace(-0.5, 0.5, W)[None, :, None] * dcol[None, None, :]
    # 纵向
    row = a.mean(axis=1)
    drow = row[0] - row[-1]
    a = a + np.linspace(-0.5, 0.5, H)[:, None, None] * drow[None, None, :]
    out = np.clip((a + noise * 0.5).round(), 0, 255).astype(np.uint8)
    return out, {"dcol_top_minus_bottom": [round(float(x), 3) for x in dcol],
                 "drow_left_minus_right": [round(float(x), 3) for x in drow], "dither_seed": seed}


def main() -> None:
    src = np.asarray(Image.open(SRC).convert("RGB"))
    up = upscale_wrap(src)
    m_wrap = seam_metrics(up)
    rep = {"source": SRC.name, "wrap_pad_px": PAD, "after_wrap_lanczos": m_wrap}
    arr = up
    if (m_wrap["seamLR_ratio"] or 0) > 0.8 or (m_wrap["seamTB_ratio"] or 0) > 0.8:
        arr, info = dc_ramp(up)
        rep["dc_ramp"] = info
        rep["after_dc_ramp"] = seam_metrics(arr)
    Image.fromarray(arr).save(OUT)
    v = arr.astype(np.float32).max(axis=2) / 255.0
    rep["v_mean"] = round(float(v.mean()), 4)
    rep["v_sd"] = round(float(v.std()), 4)
    rep["output"] = OUT.name
    rep["note"] = "CANDIDATE 技术对照；确定性（seed 固定），无新素材来源。"
    STATS.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()