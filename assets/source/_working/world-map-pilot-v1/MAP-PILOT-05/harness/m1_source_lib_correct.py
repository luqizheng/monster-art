"""M1 素材库路线 — surfacecurve CC0 手绘草地离线调色对照（CANDIDATE 技术对照）。

源文件：M1-SOURCE-LIB/downloads/oga-surfacecurve-tileable_grass.png（512²，CC0）
方向：按 M1-GRASS-PALETTE-BASELINE §5——H 归暖（81.8→62）、S 居中（0.46→0.54）、V 提亮并拉开层次。
输出：M1-SOURCE-LIB/validation/ 下校正候选图 + 2x2 平铺对照 + 统计 JSON。
不登记 manifest，不构成批准。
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


def correct(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB"))
    hsv = rgb_to_hsv_arr(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # 注意：原图 H 围绕 81.8 附近（约 47–110 区间），线性平移归暖；S 缩放居中；V 按均值/方差拉伸
    h = np.mod(h + (62.1 - 81.8) / 360.0, 1.0)
    s = np.clip(s * (0.541 / 0.462), 0.0, 1.0)
    gain = 0.585 / max(float(v.mean()), 1e-6)
    v = np.clip((v * gain - 0.585) * (0.100 / max(float(st.pstdev((v * gain).flatten())), 1e-6)) + 0.585, 0.0, 1.0)
    hsv[..., 0], hsv[..., 1], hsv[..., 2] = h, s, v
    return Image.fromarray(hsv_to_rgb_arr(hsv))


def main() -> None:
    src = Image.open(SRC)
    corr = correct(src)
    corr.save(OUT / "grass-surfacecurve-corrected-candidate.png")
    corr.resize((1024, 1024), Image.LANCZOS).save(OUT / "grass-surfacecurve-corrected-candidate-2x-upscaled.png")
    rep = {
        "source": str(SRC.name),
        "before": stats(rgb_to_hsv_arr(np.asarray(src.convert("RGB")))),
        "after": stats(rgb_to_hsv_arr(np.asarray(corr))),
        "note": "CANDIDATE 技术对照；未做人工复核与引擎验证。",
    }
    (OUT / "grass-surfacecurve-correction-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    # 2x2 平铺对照
    tw = 512
    tile = Image.new("RGB", (tw * 2, tw * 2))
    for y in (0, tw):
        for x in (0, tw):
            tile.paste(corr.resize((tw, tw), Image.LANCZOS), (x, y))
    tile.save(OUT / "grass-surfacecurve-corrected-tiled-2x2.png")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()