"""M1 草地低频底图（程序化、确定性）— CANDIDATE 技术对照。

目的：P4 三层结构里的「低频唯一底图」——消除平铺层的同构重复，提供大尺度色温色斑。
方法：固定种子多倍频 value noise → HSV 映射到参考区间（H 62 / S 0.54 / V 0.58 / V sd 0.10），
      HSV → RGB。覆盖 2048×1152（世界 extent 4096×2304 的一半；分辨率 OPEN）。
输出：M1-SOURCE-LIB/validation/grass-base-lowfreq-2048x1152-candidate.png + stats。
不登记 manifest；待真人评审与引擎验证。
"""
from __future__ import annotations

import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M1-SOURCE-LIB" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 2048, 1152
SEED = 20261216


def smooth_noise(rng: np.random.Generator, gw: int, gh: int, w: int, h: int) -> np.ndarray:
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def main() -> None:
    rng = np.random.default_rng(SEED)

    # 多倍频：大色斑为主 + 中/小尺度轻微起伏
    n = (0.60 * smooth_noise(rng, 6, 4, W, H)
         + 0.28 * smooth_noise(rng, 12, 7, W, H)
         + 0.12 * smooth_noise(rng, 24, 14, W, H))
    n -= n.mean()
    n /= n.std()

    hnoise = smooth_noise(rng, 8, 5, W, H)
    snoise = smooth_noise(rng, 8, 5, W, H)

    v = np.clip(0.58 + 0.10 * n, 0.30, 0.80)
    s = np.clip(0.542 + 0.03 * snoise, 0.35, 0.70)
    hdeg = np.mod(62.0 + 2.5 * hnoise, 360.0)

    hsv = np.zeros((H, W, 3), dtype=np.uint8)
    hsv[..., 0] = (np.round(hdeg / 360.0 * 255.0).astype(np.int32) % 256).astype(np.uint8)
    hsv[..., 1] = np.round(s * 255.0).clip(0, 255).astype(np.uint8)
    hsv[..., 2] = np.round(v * 255.0).clip(0, 255).astype(np.uint8)
    rgb = np.asarray(Image.fromarray(hsv, mode="HSV").convert("RGB"))

    out_path = OUT / "grass-base-lowfreq-2048x1152-candidate.png"
    Image.fromarray(rgb).save(out_path)

    g = rgb.astype(np.float64)
    rep = {
        "seed": SEED,
        "size": [W, H],
        "octaves": {"6x4": 0.60, "12x7": 0.28, "24x14": 0.12},
        "target": {"H": 62.0, "S": 0.542, "V": 0.58, "V_sd": 0.10},
        "actual": {
            "V_sd_pixel": round(float(g[..., 1].std() / 255.0), 4),
            "V_mean_pixel": round(float(g[..., 1].mean() / 255.0), 4),
            "R_mean": round(float(g[..., 0].mean()), 2),
            "G_mean": round(float(g[..., 1].mean()), 2),
            "B_mean": round(float(g[..., 2].mean()), 2),
        },
        "note": "CANDIDATE 技术对照；不构成批准。",
    }
    (OUT / "grass-base-lowfreq-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()