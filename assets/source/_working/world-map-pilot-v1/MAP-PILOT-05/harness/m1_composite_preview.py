"""M1 草地三层合成离线预览（CANDIDATE 技术对照）。

输入：低频底图 grass-base-lowfreq-2048x1152-candidate.png
      + 干净无缝细节 grass-surfacecurve-clean-seamless-512.png（按世界周期平铺）
混合方式对照：
  A) mix 0.85  —— 探针 O 基线（mid_strength 0.85）
  B) mix 0.60
  C) detail-as-luminance  —— base × (detail_L / mean_detail_L)
输出：M1-SOURCE-LIB/validation/m1-composite-*.png 与 compare 条带。
不登记 manifest；不构成批准。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M1-SOURCE-LIB" / "validation"

BASE = OUT / "grass-base-lowfreq-2048x1152-candidate.png"
DETAIL = OUT / "grass-surfacecurve-clean-seamless-512.png"

# 底图 2048×1152 代表世界 extent 4096×2304（0.5×）；
# 细节层平铺世界周期 2048px → 在底图坐标系里周期 1024px。
BASE_W, BASE_H = 2048, 1152
DETAIL_PERIOD_BASE_PX = 1024


def tile_detail(detail: Image.Image, period_px: int, w: int, h: int) -> np.ndarray:
    d = detail.resize((period_px, period_px), Image.LANCZOS)
    d_arr = np.asarray(d).astype(np.float32)
    reps_y = h // period_px + 1
    reps_x = w // period_px + 1
    tiled = np.tile(d_arr, (reps_y, reps_x, 1))[:h, :w]
    return tiled


def main() -> None:
    base = np.asarray(Image.open(BASE).convert("RGB")).astype(np.float32)
    detail = Image.open(DETAIL).convert("RGB")
    mid = tile_detail(detail, DETAIL_PERIOD_BASE_PX, BASE_W, BASE_H)

    variants = {}
    variants["mix085"] = np.clip(base * 0.15 + mid * 0.85, 0, 255)
    variants["mix060"] = np.clip(base * 0.40 + mid * 0.60, 0, 255)
    lum = mid.mean(axis=2, keepdims=True)
    lum_mean = float(lum.mean())
    variants["lummul"] = np.clip(base * (lum / lum_mean), 0, 255)
    base_luma = base.mean(axis=2, keepdims=True)
    variants["detail_on_base"] = np.clip(mid * (base_luma / float(base_luma.mean())), 0, 255)

    stats = {}
    for name, arr in variants.items():
        im = Image.fromarray(arr.round().astype(np.uint8))
        p = OUT / f"m1-composite-{name}.png"
        im.save(p)
        g = arr
        stats[name] = {
            "mean_rgb": [round(float(g[..., i].mean()), 2) for i in range(3)],
            "luma_sd": round(float(g.mean(axis=2).std()), 2),
        }
    (OUT / "m1-composite-stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    # 对照条带：mix085 / mix060 / lummul / 参考裁块（200×200 放大到 384）
    ref = Image.open(r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png").convert("RGB")
    refcrop = ref.crop((700, 150, 900, 350)).resize((384, 384), Image.LANCZOS)
    tiles = [Image.open(OUT / f"m1-composite-{n}.png").crop((0, 0, 512, 512)).resize((384, 384), Image.LANCZOS)
             for n in ("mix085", "mix060", "lummul")] + [refcrop]
    strip = Image.new("RGB", (384 * 4, 384), (30, 30, 30))
    for i, t in enumerate(tiles):
        strip.paste(t, (i * 384, 0))
    strip.save(OUT / "m1-composite-compare-sheet.png")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()