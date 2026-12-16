"""T1 过渡样板（草地 ↔ 裸土）离线合成预览 —— detail-on-base 语义 × mask 混合（CANDIDATE）。

两侧各自按 detail_on_base 合成 → 按 mask 线性混合：
  comp(base, detail) = clip(detail_tiled * luma(base) / mean(luma(base)))
  final = comp_grass * (1 - m) + comp_soil * m
细节贴图平铺周期 = 1024 底图像素（= 世界 2048px，对应引擎 tile 2048）。
luma 口径 = Rec.601（0.299/0.587/0.114），与引擎 shader 一致。
输出：T1-TRANSITION/validation/t1-transition-preview-2048x1152.png、
      t1-transition-boundary-crop-1024x576.png、t1-transition-preview-1024x576.png、t1-transition-stats.json。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
VAL = ROOT / "M1-SOURCE-LIB" / "validation"
OUT = ROOT / "T1-TRANSITION" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

LW = np.array([0.299, 0.587, 0.114], dtype=np.float32)

BASE_G = VAL / "grass-base-lowfreq-2048x1152-candidate.png"
DETAIL_G = VAL / "grass-surfacecurve-clean-seamless-1024.png"
BASE_S = OUT / "soil-base-lowfreq-2048x1152-candidate.png"
DETAIL_S = OUT / "soil-farm_soil-detail-1024-candidate.png"
MASK = OUT / "t1-mask-2048x1152.png"

W, H = 2048, 1152
PERIOD = 1024  # 底图像素


def tile_detail(detail: Image.Image, period_px: int, w: int, h: int) -> np.ndarray:
    d = detail.resize((period_px, period_px), Image.LANCZOS)
    d_arr = np.asarray(d).astype(np.float32)
    reps_y = h // period_px + 1
    reps_x = w // period_px + 1
    return np.tile(d_arr, (reps_y, reps_x, 1))[:h, :w]


def detail_on_base(base: np.ndarray, detail: Image.Image) -> np.ndarray:
    tiled = tile_detail(detail, PERIOD, base.shape[1], base.shape[0])
    bl = base @ LW
    return np.clip(tiled * (bl / float(bl.mean()))[..., None], 0.0, 255.0)


def main() -> None:
    base_g = np.asarray(Image.open(BASE_G).convert("RGB")).astype(np.float32)
    base_s = np.asarray(Image.open(BASE_S).convert("RGB")).astype(np.float32)
    dg = Image.open(DETAIL_G).convert("RGB")
    ds = Image.open(DETAIL_S).convert("RGB")
    m = np.asarray(Image.open(MASK).convert("RGB")).astype(np.float32)[..., 0] / 255.0

    cg = detail_on_base(base_g, dg)
    cs = detail_on_base(base_s, ds)
    final = cg * (1.0 - m[..., None]) + cs * m[..., None]

    out_im = Image.fromarray(final.round().clip(0, 255).astype(np.uint8))
    out_im.save(OUT / "t1-transition-preview-2048x1152.png")
    out_im.resize((1024, 576), Image.LANCZOS).save(OUT / "t1-transition-preview-1024x576.png")

    # 边界特写：取 x=1024 列 mask 0.5 交点所在行，裁 1024×576
    col = m[:, 1024]
    yc = int(np.argmin(np.abs(col - 0.5)))
    y0 = int(np.clip(yc - 288, 0, H - 576))
    x0 = 1024 - 512
    out_im.crop((x0, y0, x0 + 1024, y0 + 576)).save(OUT / "t1-transition-boundary-crop-1024x576.png")

    lf = final @ LW
    gl = float((m < 0.01).mean())
    sl = float((m > 0.99).mean())
    bd = (m > 0.01) & (m < 0.99)
    stats = {
        "grass_region": {"area": round(gl, 4), "luma_mean": round(float(lf[m < 0.01].mean() / 255.0), 4),
                          "luma_sd": round(float(lf[m < 0.01].std() / 255.0), 4)},
        "soil_region": {"area": round(sl, 4), "luma_mean": round(float(lf[m > 0.99].mean() / 255.0), 4),
                         "luma_sd": round(float(lf[m > 0.99].std() / 255.0), 4)},
        "band": {"area": round(float(bd.mean()), 4), "luma_sd": round(float(lf[bd].std() / 255.0), 4)},
        "detail_period_base_px": PERIOD,
        "detail_period_world_px": PERIOD * 2,
        "boundary_crop_origin": [x0, y0],
        "note": "CANDIDATE 技术对照；未做真人美术评审。",
    }
    (OUT / "t1-transition-stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()