# -*- coding: utf-8 -*-
"""P2e 碎石候选 3/4 锚点测量（CANDIDATE，只读）。口径同 p2c_anchor_measure。"""
import json
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALID = os.path.join(ROOT, "M4-SPRITES", "validation")
OUT = os.path.join(ROOT, "validation", "godot", "p2e-m8", "p2e-anchor-measure.json")

SPEC = [
    ("l3-rock-scree-3q-a", "l3-rock-scree-3q-a-game-50px.png", 54),
    ("l3-rock-scree-3q-b", "l3-rock-scree-3q-b-game-50px.png", 54),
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
        "contact": [round(contact_x, 1), round(contact_y, 1)],
        "sprite_offset_to_contact_at_center": [round(cx - contact_x, 1), round(cy - contact_y, 1)],
        "crown_north_of_contact": [round(crown_x - contact_x, 1), round(crown_y - contact_y, 1)],
    }


res = {"schema": "p2e-anchor-measure-v1", "status": "CANDIDATE", "sprites": {}}
for sid, fn, canvas in SPEC:
    res["sprites"][sid] = measure(os.path.join(VALID, fn), canvas)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
