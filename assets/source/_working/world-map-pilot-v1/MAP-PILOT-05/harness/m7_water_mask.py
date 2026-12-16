# -*- coding: utf-8 -*-
"""L4 水文 mask 探针：蜿蜒河 + 两个池塘，确定性 fBm 扰动（CANDIDATE / PROPOSED）。

底图 2048×1152（1 px = 2 世界 px）。输出 RGBA mask：
  R = 水路覆盖强度（0..1，软边）；G = 水深（0 岸线 → 1 深水，按距岸距离）；B/A 留空。
水色与岸线过渡由 shader 按 R/G 混合；本脚本不发明最终水文事实，几何为探针占位。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M7-STITCH" / "validation"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 2048, 1152
SEED = 20261226


def smooth_noise(rng, gw, gh, w, h):
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    n = np.array(Image.fromarray(g, mode="F").resize((w, h), Image.BICUBIC), dtype=np.float32, copy=True)
    n -= n.mean()
    sd = n.std()
    return n / (sd if sd > 1e-6 else 1.0)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def main():
    rng = np.random.default_rng(SEED)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)

    # 河流：纵向蜿蜒中心曲线（正弦叠加），宽度中段宽、两头收窄。
    # SDF：河内部 q<0（内为负距），smoothstep 负距→水(1)、正距→干(0)，喂入 -q。
    cx = 0.50 * W + 0.09 * W * np.sin(ys / (0.20 * H) * 2.0 * np.pi) + 0.035 * W * np.sin(ys / (0.09 * H) * 2.0 * np.pi)
    river_half_w = 26.0 + 14.0 * np.sin(ys / (0.5 * H) * np.pi)  # 底图 px
    river_q = np.abs(xs - cx) - river_half_w
    river = smoothstep(0.5 - river_q / (2.0 * 18.0))

    # 池塘：右上 + 左下各一椭圆（对应 demo 两处静水）。内部 f>0 → 水(1)。
    def blob(cx, cy, rx, ry, hw):
        q = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)
        f = (1.0 - q) * min(rx, ry)
        return smoothstep(0.5 + f / (2.0 * hw))

    pond1 = blob(0.78 * W, 0.24 * H, 64.0, 52.0, 20.0)
    pond2 = blob(0.10 * W, 0.80 * H, 52.0, 42.0, 20.0)

    water = np.clip(river + pond1 + pond2, 0.0, 1.0)

    # 水深：距岸近似——用水路强度映射，强覆盖处深水；再叠一层低频深浅斑块
    depth = smoothstep((water - 0.55) / 0.45)
    patch = 0.5 + 0.5 * smooth_noise(rng, 10, 6, W, H)
    depth = np.clip(depth * (0.75 + 0.25 * patch), 0.0, 1.0)

    r8 = (water * 255.0).clip(0, 255).astype(np.uint8)
    g8 = (depth * 255.0).clip(0, 255).astype(np.uint8)
    b8 = np.zeros_like(r8)
    a8 = np.full_like(r8, 255)
    Image.fromarray(np.stack([r8, g8, b8, a8], axis=-1), mode="RGBA").save(OUT / "water-mask-2048x1152.png")

    rep = {
        "seed": SEED, "size": [W, H], "world_size": [4096, 2304],
        "encoding": "RGBA water mask: R=water coverage (soft), G=depth 0 shore->1 deep, B/A reserved",
        "features": {"river": "winding vertical, half-width 26-40 base px", "ponds": ["x0.78W y0.24H 64x52", "x0.10W y0.80H 52x42"]},
        "water_fraction": round(float((water > 0.99).mean()), 4),
        "depth_mean": round(float(depth[water > 0.5].mean()), 4) if (water > 0.5).any() else 0.0,
        "palette_ref_demo": {"deep_rgb": [74, 99, 108], "shallow_rgb": [95, 123, 134], "source": "demo 1942x1214 抽样，仅调色起点"},
        "note": "CANDIDATE 探针；水路几何/带宽/位置为 PROPOSED 占位，不代表最终世界水文；水色与波纹待美术定版。",
    }
    (OUT / "water-mask-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
