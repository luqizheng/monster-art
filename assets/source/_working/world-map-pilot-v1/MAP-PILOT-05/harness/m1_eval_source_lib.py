"""M1 素材库路线 — CC0 候选离线评估（色板 / 接缝连续性 / 明暗层次）。

输入：M1-SOURCE-LIB/downloads/ 下已记录的 CC0 下载文件（来源与许可见 README.md）。
输出：M1-SOURCE-LIB/source-lib-eval.json。

所有统计为 AI 离线初筛，不构成真人美术/法务审核通过；CANDIDATE 不登记 assets manifest。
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
DOWNLOADS = LIB / "downloads"


def hsv_stats(im: Image.Image) -> dict:
    im = im.convert("RGB")
    im.thumbnail((512, 512))
    flat = np.asarray(im).reshape(-1, 3).astype(np.float64) / 255.0
    arr = np.array([colorsys.rgb_to_hsv(*p) for p in flat])
    h, s, v = arr[:, 0] * 360.0, arr[:, 1], arr[:, 2]

    def q(a):
        a = np.sort(a)
        n = len(a)
        return {"q25": round(float(a[n // 4]), 3), "med": round(float(a[n // 2]), 3),
                "q75": round(float(a[3 * n // 4]), 3), "sd": round(float(st.pstdev(a)), 3)}

    return {"H": q(h), "S": q(s), "V": q(v)}


def seam_ratio(im: Image.Image) -> dict:
    """接缝连续性：wrap 边相邻列/行的平均绝对差 ÷ 图像内部相邻列/行的平均绝对差。

    比值 ≈ 1 表示接缝与内部一样连续（无缝）；明显 > 1 表示接缝可辨。
    """
    a = np.asarray(im.convert("RGB")).astype(np.float64)
    if max(a.shape[0], a.shape[1]) > 1024:
        # 降采样避免 JPEG 噪声主导；保持整数
        im2 = im.convert("RGB")
        im2.thumbnail((1024, 1024))
        a = np.asarray(im2).astype(np.float64)
    # 按行/列平均，降低噪声
    col = a.mean(axis=0)  # (W,3)
    row = a.mean(axis=1)  # (H,3)
    v_seam = np.abs(col[0] - col[-1]).mean()
    h_seam = np.abs(row[0] - row[-1]).mean()
    v_int = np.abs(np.diff(col[24:-24], axis=0)).mean() if col.shape[0] > 60 else np.abs(np.diff(col, axis=0)).mean()
    h_int = np.abs(np.diff(row[24:-24], axis=0)).mean() if row.shape[0] > 60 else np.abs(np.diff(row, axis=0)).mean()
    return {
        "vertical_seam_ratio": round(float(v_seam / v_int), 3) if v_int > 1e-9 else None,
        "horizontal_seam_ratio": round(float(h_seam / h_int), 3) if h_int > 1e-9 else None,
    }


def lowfreq_span(im: Image.Image) -> float:
    """低频色斑强度：16px 块均值的明度标准差（越大层次越丰富）。"""
    g = np.asarray(im.convert("L")).astype(np.float64)
    h, w = g.shape[0] // 16 * 16, g.shape[1] // 16 * 16
    g = g[:h, :w].reshape(h // 16, 16, w // 16, 16).mean(axis=(1, 3))
    return round(float(st.pstdev(g.flatten())), 3)


def main() -> None:
    out = {}
    for p in sorted(DOWNLOADS.glob("*")):
        if p.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue
        im = Image.open(p)
        has_alpha = im.mode in ("RGBA", "LA")
        entry = {
            "size": list(im.size),
            "mode": im.mode,
            "alpha_range": None,
            "hsv": hsv_stats(im),
            "seam": seam_ratio(im),
            "lowfreq_luma_sd_16px": lowfreq_span(im),
        }
        if has_alpha:
            a = np.asarray(im.convert("RGBA"))[..., 3]
            entry["alpha_range"] = [int(a.min()), int(a.max())]
        out[p.name] = entry
    (LIB / "source-lib-eval.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()