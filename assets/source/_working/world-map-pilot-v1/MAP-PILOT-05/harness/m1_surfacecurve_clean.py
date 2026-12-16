"""M1 素材库路线 — surfacecurve CC0 手绘草：去杂点 + 无缝化 + 调色（CANDIDATE 技术对照）。

步骤（确定性）：
1) 去杂点：HSV 检出粉红/红色像素（h<40 或 h>290，S>0.25），1px 膨胀后以邻域非杂点像素均值替换；
2) 调色：H/S/V 对齐参考点 (H 62.1, S 0.541, V 0.580, V sd 0.10)；
3) 无缝化：垂直 wrap 的低频亮度台阶补偿（行均值差 diff；按行加 -diff/2 → +diff/2 线性斜坡，
   亚 LSB 以固定种子抖动量化实现）；水平 wrap 接缝原已连续（比值 < 1），不改动；
4) 输出 512² 与 Lanczos 2×/4× 放大 1024²/2048²（上采样仅作观感参考，待定是否采用）。

输出：M1-SOURCE-LIB/validation/ ；全部 CANDIDATE，不登记 manifest。
"""
from __future__ import annotations

import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIB = ROOT / "M1-SOURCE-LIB"
SRC = LIB / "downloads" / "oga-surfacecurve-tileable_grass.png"
OUT = LIB / "validation"
OUT.mkdir(parents=True, exist_ok=True)


def rgb_to_hsv_arr(arr: np.ndarray) -> np.ndarray:
    flat = arr.reshape(-1, 3).astype(np.float64) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in flat])
    return hsv.reshape(arr.shape)


def hsv_to_rgb_arr(hsv: np.ndarray) -> np.ndarray:
    flat = hsv.reshape(-1, 3)
    rgb = np.array([colorsys.hsv_to_rgb(*p) for p in flat])
    return (rgb.reshape(hsv.shape) * 255.0).round().clip(0, 255).astype(np.uint8)


def stats(hsv: np.ndarray) -> dict:
    h, s, v = hsv[..., 0] * 360.0, hsv[..., 1], hsv[..., 2]

    def q(a):
        a = np.sort(a.flatten())
        n = len(a)
        return {"q25": round(float(a[n // 4]), 3), "med": round(float(a[n // 2]), 3),
                "q75": round(float(a[3 * n // 4]), 3), "sd": round(float(st.pstdev(a.flatten())), 3)}

    return {"H": q(h), "S": q(s), "V": q(v)}


def remove_red_specks(arr: np.ndarray) -> tuple[np.ndarray, int]:
    """HSV 检出红/粉像素 → 1px 膨胀 → 邻域非杂点均值替换。返回 (arr_clean, n_masked)."""
    hsv = rgb_to_hsv_arr(arr)
    h, s = hsv[..., 0] * 360.0, hsv[..., 1]
    red = ((h < 40) | (h > 290)) & (s > 0.25)
    # 1px 膨胀
    dil = red.copy()
    dil[1:, :] |= red[:-1, :]
    dil[:-1, :] |= red[1:, :]
    dil[:, 1:] |= red[:, :-1]
    dil[:, :-1] |= red[:, 1:]
    out = arr.astype(np.float64).copy()
    ys, xs = np.where(dil)
    H, W = arr.shape[:2]
    rad = 5
    for y, x in zip(ys, xs):
        y0, y1 = max(0, y - rad), min(H, y + rad + 1)
        x0, x1 = max(0, x - rad), min(W, x + rad + 1)
        win = arr[y0:y1, x0:x1].astype(np.float64)
        m = ~dil[y0:y1, x0:x1]
        if m.sum() > 0:
            out[y, x] = win[m].mean(axis=0)
    return np.clip(out.round(), 0, 255).astype(np.uint8), int(dil.sum())


def seamless_vertical(arr: np.ndarray, seed: int = 20261216) -> tuple[np.ndarray, dict]:
    """消除垂直 wrap 的行均值台阶：按行加 -diff/2 → +diff/2 线性斜坡。

    8-bit 下 diff < 1 级（亚 LSB），直接 round 会被取整吞掉；故用固定种子
    的 [-0.5,0.5) 抖动噪声在量化时实现亚 LSB 斜坡（确定性、可复现）。
    """
    a = arr.astype(np.float64)
    H = a.shape[0]
    top = a[0].mean(axis=0)
    bot = a[-1].mean(axis=0)
    diff = top - bot  # (3,)
    ramp = np.linspace(-0.5, 0.5, H)[:, None, None] * diff[None, None, :]
    rng = np.random.default_rng(seed)
    noise = rng.uniform(-0.5, 0.5, a.shape)
    out = np.clip((a + ramp + noise).round(), 0, 255).astype(np.uint8)
    return out, {"top_minus_bottom_mean_rgb": [round(float(x), 3) for x in diff], "dither_seed": seed}


def grade(arr: np.ndarray) -> np.ndarray:
    hsv = rgb_to_hsv_arr(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    h = np.mod(h + (62.1 - 81.8) / 360.0, 1.0)
    s = np.clip(s * (0.541 / 0.462), 0.0, 1.0)
    gain = 0.585 / max(float(v.mean()), 1e-6)
    v = np.clip((v * gain - 0.585) * (0.100 / max(float(st.pstdev((v * gain).flatten())), 1e-6)) + 0.585, 0.0, 1.0)
    hsv[..., 0], hsv[..., 1], hsv[..., 2] = h, s, v
    return hsv_to_rgb_arr(hsv)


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
        "seamLR_ratio": round(float(vs / vi), 3) if vi > 1e-9 else None,
        "seamTB_ratio": round(float(hs / hi), 3) if hi > 1e-9 else None,
    }


def main() -> None:
    src = Image.open(SRC).convert("RGB")
    arr = np.asarray(src)
    before_seam = seam_metrics(arr)

    clean, n_speck = remove_red_specks(arr)
    graded0 = grade(clean)
    seamed, seam_info = seamless_vertical(graded0)
    graded = seamed

    out512 = Image.fromarray(graded)
    out512.save(OUT / "grass-surfacecurve-clean-seamless-512.png")
    out1024 = out512.resize((1024, 1024), Image.LANCZOS)
    out1024.save(OUT / "grass-surfacecurve-clean-seamless-1024.png")
    out2048 = out512.resize((2048, 2048), Image.LANCZOS)
    out2048.save(OUT / "grass-surfacecurve-clean-seamless-2048.png")

    rep = {
        "steps": ["remove red specks (HSV mask + 1px dilate + 5px neighbor mean)",
                  "vertical wrap DC ramp correction", "HSV grade to reference point",
                  "lanczos upscale 2x / 4x"],
        "speck_pixels_replaced": n_speck,
        "seam_before": before_seam,
        "seam_after_grade": seam_metrics(graded),
        "dc_ramp": seam_info,
        "hsv_after": stats(rgb_to_hsv_arr(graded)),
        "note": "CANDIDATE 技术对照；未做真人美术评审与 Godot 引擎验证。",
    }
    (OUT / "grass-surfacecurve-clean-seamless-stats.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()