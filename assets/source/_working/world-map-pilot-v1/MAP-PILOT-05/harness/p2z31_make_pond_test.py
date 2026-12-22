# -*- coding: utf-8 -*-
"""p2z31: build a synthetic pond/river test backdrop + aligned water mask for shadow-clipping tests.

NOT an art asset: the grass is the existing clean seamless grass texture, the river is a procedural
teal band on the right side used only to verify that engine-drawn shadows are clipped by a water mask.
Outputs (harness/godot-harness-p2z31-sun-shadow-water-overlap/textures):
  - backdrop_pond_1024.png : grass + procedural river band (RGB)
  - water_mask_1024.png    : white = water, black = land (L, soft bank edge)
"""
import math
import os
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
GRASS = os.path.join(PILOT, "M1-SOURCE-LIB", "validation", "grass-surfacecurve-clean-seamless-1024-v2.png")
OUT = os.path.join(HERE, "godot-harness-p2z31-sun-shadow-water-overlap", "textures")
os.makedirs(OUT, exist_ok=True)

W = H = 1024
rng_seed = 20261222


def bank_x(y):
    # wavy left bank around x = 770..840
    return 765.0 + 34.0 * math.sin(y / 118.0) + 14.0 * math.sin(y / 43.0 + 1.3)


mask = Image.new("L", (W, H), 0)
mp = mask.load()
for y in range(H):
    bx = bank_x(y)
    for x in range(W):
        t = (x - bx) / 26.0  # soft bank
        if t <= 0.0:
            v = 0.0
        elif t >= 1.0:
            v = 1.0
        else:
            v = t * t * (3.0 - 2.0 * t)
        # second small pond near lower-left for a standalone water spot
        cx, cy = 405.0, 880.0
        d = math.sqrt(((x - cx) / 150.0) ** 2 + ((y - cy) / 82.0) ** 2)
        p = 0.0 if d >= 1.0 else (1.0 if d <= 0.86 else (1.0 - (d - 0.86) / 0.14))
        mp[x, y] = int(max(v, p) * 255)
mask.save(os.path.join(OUT, "water_mask_1024.png"))

grass = Image.open(GRASS).convert("RGB").resize((W, H), Image.LANCZOS)
mask_blur = mask.filter(ImageFilter.GaussianBlur(1.2))
m = mask_blur.load()
gp = grass.load()
out = Image.new("RGB", (W, H))
op = out.load()
for y in range(H):
    for x in range(W):
        w = m[x, y] / 255.0
        if w <= 0.001:
            op[x, y] = gp[x, y]
            continue
        # procedural teal water with gentle ripple bands + bank darkening
        n = (math.sin(x * 0.055 + y * 0.021) + math.sin(x * 0.021 - y * 0.047 + 1.7)) * 0.5
        r = 52 + 14 * n
        g = 116 + 20 * n
        b = 128 + 22 * n
        # shallow/bank tint toward green-brown
        edge = max(0.0, 1.0 - min(1.0, abs(bank_x(y) - x) / 30.0))
        if y > 760 and x < 620:
            edge = max(edge, max(0.0, 1.0 - w * 2.2) * 0.0)
        r = r * (1 - 0.22 * (1 - w)) + 60 * 0.22 * (1 - w)
        g = g * (1 - 0.22 * (1 - w)) + 88 * 0.22 * (1 - w)
        b = b * (1 - 0.22 * (1 - w)) + 70 * 0.22 * (1 - w)
        op[x, y] = (
            int(gp[x, y][0] * (1 - w) + r * w),
            int(gp[x, y][1] * (1 - w) + g * w),
            int(gp[x, y][2] * (1 - w) + b * w),
        )
out.save(os.path.join(OUT, "backdrop_pond_1024.png"))
print("wrote", OUT, "bank x range", round(min(bank_x(y) for y in range(H)), 1), round(max(bank_x(y) for y in range(H)), 1))