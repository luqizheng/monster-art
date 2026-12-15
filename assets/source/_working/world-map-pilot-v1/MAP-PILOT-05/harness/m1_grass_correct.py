"""M1 草地离线色彩/频段校正对照（确定性后处理，CANDIDATE 技术对照）。

目的：按 M1-GRASS-PALETTE-BASELINE.md §5 方向，在 R2M 两层上做确定性 HSV 校正与
层次拉伸，输出前后对照图与统计，验证离线后处理能否把色板拉向参考区间。

产出物全部为 CANDIDATE 技术对照，不登记 assets manifest，不构成批准。
方法：RGB -> HSV -> H 偏移 / S 缩放 / V 对比拉伸 -> RGB。不引入生成模型。
"""
from __future__ import annotations

import colorsys
import json
import pathlib
import statistics as st

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
R2 = ROOT.parent / "豆包大神" / "R2"
DETAIL = R2 / "grassland-detail-bandpass-2048-sat078.png"
BASE = R2 / "grassland-base-lowfreq-4096x2304-sat078.png"
OUT = ROOT / "validation" / "m1-correction"
OUT.mkdir(parents=True, exist_ok=True)


def rgb_to_hsv_arr(arr: np.ndarray) -> np.ndarray:
    flat = arr.reshape(-1, 3).astype(np.float64) / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in flat])
    return hsv.reshape(arr.shape)


def hsv_to_rgb_arr(hsv: np.ndarray) -> np.ndarray:
    flat = hsv.reshape(-1, 3)
    rgb = np.array([colorsys.hsv_to_rgb(*p) for p in flat])
    return (rgb.reshape(hsv.shape) * 255.0).round().clip(0, 255).astype(np.uint8)


def stretch_v(v: np.ndarray, center: float, target_sd: float) -> np.ndarray:
    cur_sd = st.pstdev(v.flatten())
    gain = target_sd / cur_sd if cur_sd > 1e-6 else 1.0
    return np.clip(center + (v - center) * gain, 0.0, 1.0)


def stats(hsv: np.ndarray) -> dict:
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    def q(a):
        a = np.sort(a.flatten())
        n = len(a)
        return {"q25": round(float(a[n // 4]), 3), "med": round(float(a[n // 2]), 3),
                "q75": round(float(a[3 * n // 4]), 3), "sd": round(float(st.pstdev(a.flatten())), 3)}
    return {"H": q(h), "S": q(s), "V": q(v)}


def correct_detail(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB"))
    hsv = rgb_to_hsv_arr(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # H: 81 -> 62（暖橄榄黄）；S: 0.80 -> 0.54；V: sd 0.025 -> ~0.085
    h = np.mod(h - 81 / 360 + 62 / 360, 1.0)
    s = np.clip(s * (0.541 / 0.799), 0.0, 1.0)
    v = stretch_v(v, 0.561, 0.085)
    hsv[..., 0], hsv[..., 1], hsv[..., 2] = h, s, v
    return Image.fromarray(hsv_to_rgb_arr(hsv))


def correct_base(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB"))
    hsv = rgb_to_hsv_arr(arr)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # H: 136 -> 62；S: 0.173 -> 0.52；V 拉开分布
    h = np.mod(h - 136 / 360 + 62 / 360, 1.0)
    s = np.clip(s * (0.52 / 0.173), 0.0, 1.0)
    v = stretch_v(v, 0.494, 0.080)
    hsv[..., 0], hsv[..., 1], hsv[..., 2] = h, s, v
    out = hsv_to_rgb_arr(hsv)
    # 去边框：四边内缩 20px 镜像翻转贴边，覆盖原浅绿边框
    b = 20
    out[:b, :] = out[b:2 * b, :][::-1, :]
    out[-b:, :] = out[-2 * b:-b, :][::-1, :]
    out[:, :b] = out[:, b:2 * b][:, ::-1]
    out[:, -b:] = out[:, -2 * b:-b][:, ::-1]
    return Image.fromarray(out)


def main() -> None:
    detail = Image.open(DETAIL)
    base = Image.open(BASE)
    detail_c = correct_detail(detail)
    base_c = correct_base(base)

    detail_c.save(OUT / "grass-detail-corrected-candidate.png")
    base_c.save(OUT / "grass-base-corrected-candidate.png")

    report = {
        "method": "deterministic HSV post-process (H shift / S scale / V contrast stretch / base border mirror)",
        "detail_before": stats(rgb_to_hsv_arr(np.asarray(detail.convert('RGB')))),
        "detail_after": stats(rgb_to_hsv_arr(np.asarray(detail_c.convert('RGB')))),
        "base_before": stats(rgb_to_hsv_arr(np.asarray(base.convert('RGB')))),
        "base_after": stats(rgb_to_hsv_arr(np.asarray(base_c.convert('RGB')))),
        "note": "CANDIDATE 技术对照；色板区间待真人定版；未做无缝化与引擎 Shader 验证。",
    }
    (OUT / "m1-correction-stats.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # 对照拼图：原细节 / 校正细节 / 原底图 / 校正底图（缩略并排）
    def thumb(im: Image.Image, w: int = 320) -> Image.Image:
        t = im.copy(); t.thumbnail((w, w)); return t
    strip_h = 260
    tiles = [thumb(detail), thumb(detail_c), thumb(base), thumb(base_c)]
    canvas = Image.new("RGB", (320 * 4, strip_h), (255, 255, 255))
    for i, t in enumerate(tiles):
        canvas.paste(t, (320 * i + (320 - t.width) // 2, (strip_h - t.height) // 2))
    canvas.save(OUT / "m1-correction-comparison.png")
    print("written", OUT)


if __name__ == "__main__":
    main()
