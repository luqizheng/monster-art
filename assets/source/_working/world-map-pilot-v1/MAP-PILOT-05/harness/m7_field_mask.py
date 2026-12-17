# -*- coding: utf-8 -*-
"""L5 农田地块 mask 探针：方块田块（金麦 / 青绿作物），确定性布局（CANDIDATE / PROPOSED）。

底图 2048×1152（1 px = 2 世界 px）。输出 RGBA mask：
  R = 地块覆盖强度（0..1，软边）；G = 作物类型（0 金麦 → 1 青绿菜）；B/A 留空。
作物材质由 shader 按 R/G 混合 + 垄行纹理；本脚本不发明最终聚落/农田事实，几何为探针占位。
正式农田分区须接模拟层或地理数据；田埂/围栏/房屋另接建筑套件。
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "M7-STITCH" / "validation"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 2048, 1152
SEED = 20261228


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
    edge = 9.0  # 软边半带宽（底图 px）

    # 田块定义：归一化中心 + 半宽/半高（归一化）+ 类型（0 麦 / 1 菜）。
    # 两个农田组团均落在左上纯红草地带（避开裸岩丘陵、裸土斑块、水、路）；
    # 与森林布局的零星重叠为占位探针，正式分区接模拟层后由布局避让。
    fields = [
        # 上组团（近聚落环路以北）
        (0.135, 0.155, 0.060, 0.052, 0.0),
        (0.255, 0.150, 0.062, 0.050, 1.0),
        (0.130, 0.275, 0.058, 0.052, 0.0),
        (0.255, 0.270, 0.060, 0.052, 0.0),
        # 下组团（同草带向南）
        (0.135, 0.430, 0.060, 0.052, 0.0),
        (0.255, 0.425, 0.062, 0.050, 1.0),
        (0.130, 0.550, 0.058, 0.052, 0.0),
        (0.255, 0.545, 0.060, 0.052, 0.0),
    ]

    cover = np.zeros((H, W), dtype=np.float32)
    crop_type = np.zeros((H, W), dtype=np.float32)

    for fx, fy, fw, fh, ctype in fields:
        cx, cy = fx * W, fy * H
        hw, hh = fw * W, fh * H
        # 局部坐标（旋转 0 为主；预留 rot 字段）
        lx, ly = xs - cx, ys - cy
        # 带轻微噪声扰动边界，避免绝对矩形刻板
        jitter = 0.88 + 0.12 * smooth_noise(rng, 10, 7, W, H)
        nx = np.abs(lx) / (hw * jitter)
        ny = np.abs(ly) / (hh * jitter)
        # 圆角矩形 SDF（盒距近似）
        box = np.maximum(nx, ny)
        field = smoothstep(0.5 - (box - 1.0) * min(hw, hh) / (2.0 * edge))
        cover = np.maximum(cover, field)
        # 类型：仅在地块内部写入；交界处取先写（字段顺序），后续 max 混合时按覆盖加权在 shader 做。
        inside = field > 0.5
        crop_type[inside] = ctype

    # 统计
    field_mask = cover > 0.99
    wheat_frac = float((field_mask & (crop_type < 0.5)).mean())
    green_frac = float((field_mask & (crop_type >= 0.5)).mean())

    r8 = (cover * 255.0).clip(0, 255).astype(np.uint8)
    g8 = (crop_type * 255.0).clip(0, 255).astype(np.uint8)
    b8 = np.zeros_like(r8)
    a8 = np.full_like(r8, 255)
    Image.fromarray(np.stack([r8, g8, b8, a8], axis=-1), mode="RGBA").save(OUT / "field-mask-2048x1152.png")

    rep = {
        "seed": SEED, "size": [W, H], "world_size": [4096, 2304],
        "encoding": "RGBA field mask: R=field coverage (soft), G=crop type 0 wheat -> 1 green crop, B/A reserved",
        "features": {"plot_count": len(fields),
                     "layout": "two field clusters in upper-left pure-grass band, clear of rock/soil/water/road; plots on grass",
                     "soft_edge_base_px": edge},
        "field_fraction": round(float(field_mask.mean()), 4),
        "wheat_fraction": round(wheat_frac, 4),
        "green_fraction": round(green_frac, 4),
        "palette_ref_demo": {"note": "demo 抽样：金麦 H≈38-43 S≈0.55-0.65 V≈0.7-0.9；绿菜 H≈80-88；仅调色起点，待美术定版"},
        "note": "CANDIDATE 探针；田块位置/作物配比/边界为 PROPOSED 占位，不代表最终世界农田；正式分区接模拟层/地理数据；田埂围栏/房屋由建筑套件另接。",
    }
    (OUT / "field-mask-stats.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
