# -*- coding: utf-8 -*-
"""测量 3/4 新精灵的落地锚点：树干着地点 vs 画布中心/树冠质心（CANDIDATE，只读测量）。

输出每张精灵：
  - alpha bbox（画布坐标系，原点左上）
  - 着地锚点 contact：最底部 12% 高度条带内不透明像素的加权质心（树干底）
  - 树冠质心 centroid：上半部 alpha 加权质心
  - anchor_offset：把 contact 对齐到画布中心所需的精灵位移（x 向右为正，y 向下为正），
    即引擎里 Sprite2D.position 应取的偏移；同时给北移（-y）量。
"""
import json
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = [
    ("l3-tree-broadleaf-3q-b", "l3-tree-broadleaf-3q-b-game-64px-warm.png", 70),
    ("l3-tree-broadleaf-3q-c", "l3-tree-broadleaf-3q-c-game-68px-warm.png", 74),
]
OUT = os.path.join(ROOT, "validation", "godot", "p2-anchor", "p2-anchor-measure.json")


def measure(path, canvas):
    img = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
    a = img[..., 3] / 255.0
    ys, xs = np.where(a > 0.15)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    cx, cy = canvas / 2.0, canvas / 2.0

    # 树冠质心：alpha 加权（排除最底部 18% 树干条带）
    h = bbox[3] - bbox[1]
    crown_mask = ys < bbox[3] - 0.18 * h
    wy, wx = ys[crown_mask], xs[crown_mask]
    wa = a[wy, wx]
    crown_x = float((wx * wa).sum() / wa.sum())
    crown_y = float((wy * wa).sum() / wa.sum())

    # 着地锚点：最底部 12% 条带
    band_lo = bbox[3] - 0.12 * h
    trunk_mask = ys >= band_lo
    ty, tx = ys[trunk_mask], xs[trunk_mask]
    ta = a[ty, tx]
    contact_x = float((tx * ta).sum() / ta.sum())
    contact_y = float(ty.max())  # 最底着地行

    return {
        "canvas": canvas,
        "bbox": bbox,
        "center": [round(cx, 1), round(cy, 1)],
        "crown_centroid": [round(crown_x, 1), round(crown_y, 1)],
        "contact": [round(contact_x, 1), round(contact_y, 1)],
        # 精灵位移：让 contact 落到 root 原点（画布中心）
        "sprite_offset_to_contact_at_center": [round(cx - contact_x, 1), round(cy - contact_y, 1)],
        # 冠心相对着地锚点的北向量（y 负 = 冠在锚点北侧）
        "crown_north_of_contact": [round(crown_x - contact_x, 1), round(crown_y - contact_y, 1)],
    }


def main():
    res = {"schema": "p2-anchor-measure-v1", "status": "CANDIDATE", "sprites": {}}
    for sid, fn, canvas in SPRITES:
        p = os.path.join(ROOT, "M4-SPRITES", "validation", fn)
        res["sprites"][sid] = measure(p, canvas)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
