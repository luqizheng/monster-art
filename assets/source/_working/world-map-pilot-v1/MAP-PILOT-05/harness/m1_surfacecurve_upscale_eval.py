"""M1 细节层 1024/2048（Lanczos 2×/4× 上采样版）的接缝与色板复核。

输入：M1-SOURCE-LIB/validation/grass-surfacecurve-clean-seamless-{512,1024,2048}.png
输出：M1-SOURCE-LIB/validation/grass-surfacecurve-upscale-stats.json
"""
from __future__ import annotations

import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
VAL = ROOT / "M1-SOURCE-LIB" / "validation"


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


def main() -> None:
    rep = {}
    for size in (512, 1024, 2048):
        p = VAL / f"grass-surfacecurve-clean-seamless-{size}.png"
        arr = np.asarray(Image.open(p).convert("RGB"))
        a = arr.astype(np.float32).reshape(-1, 3)
        hsv = None
        # 用 PIL HSV（8-bit 口径）只取 V 做粗查；色板主统计见 grass-surfacecurve-clean-seamless-stats.json
        v = arr.astype(np.float32).max(axis=2) / 255.0
        rep[str(size)] = {
            "seam": seam_metrics(arr),
            "v_mean": round(float(v.mean()), 4),
            "v_sd": round(float(v.std()), 4),
        }
    (VAL / "grass-surfacecurve-upscale-stats.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()