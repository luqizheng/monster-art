# -*- coding: utf-8 -*-
"""测量第二批 3/4 精灵（针叶 A/B、林团 C、灌木 E）落地锚点偏移（CANDIDATE，只读）。

口径同 p2_anchor_measure：contact = 最底部 12% 条带不透明像素质心；offset = center - contact。
灌木无明显树干，contact 取底部条带质心；输出供 harness 接触锚点使用。
"""
import json
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALID = os.path.join(ROOT, "M4-SPRITES", "validation")
OUT = os.path.join(ROOT, "validation", "godot", "p2b-m8", "p2b-anchor-measure.json")

SPEC = [
    ("l3-tree-conifer-3q-a", "l3-tree-conifer-3q-a-game-64px-warm.png", 70),
    ("l3-tree-conifer-3q-b", "l3-tree-conifer-3q-b-game-60px-warm.png", 65),
    ("l3-forest-cluster-3q-c", "l3-forest-cluster-3q-c-game-144px-warm.png", 157),
    ("l3-bush-3q-e", "l3-bush-3q-e-game-32px-warm.png", 35),
]


def measure(path, canvas):
    img = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)
    a = img[..., 3] / 255.0
    ys, xs = np.where(a > 0.15)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    cx = cy = canvas / 2.0
    h = bbox[3] - bbox[1]
    crown_mask = ys < bbox[3] - 0.18 * h
    wy, wx = ys[crown_mask], xs[crown_mask]
    wa = a[wy, wx]
    crown_x = float((wx * wa).sum() / wa.sum())
    crown_y = float((wy * wa).sum() / wa.sum())
    band_lo = bbox[3] - 0.12 * h
    trunk_mask = ys >= band_lo
    ty, tx = ys[trunk_mask], xs[trunk_mask]
    ta = a[ty, tx]
    contact_x = float((tx * ta).sum() / ta.sum())
    contact_y = float(ty.max())
    return {
        "canvas": canvas, "bbox": bbox, "center": [round(cx, 1), round(cy, 1)],
        "crown_centroid": [round(crown_x, 1), round(crown_y, 1)],
        "contact": [ round(contact_x, 1), round(contact_y, 1)],
        "sprite_offset_to_contact_at_center": [round(cx - contact_x, 1), round(cy - contact_y, 1)],
        "crown_north_of_contact": [round(crown_x - contact_x, 1), round(crown_y - contact_y, 1)],
    }


res = {"schema": "p2b-anchor-measure-v1", "status": "CANDIDATE", "sprites": {}}
for sid, fn, canvas in SPEC:
    res["sprites"][sid] = measure(os.path.join(VALID, fn), canvas)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
