# -*- coding: utf-8 -*-
"""p2z30: build the 3-sun comparison sheet and archive the probe outputs.

Reads the three Godot screenshots (afternoon / noon / evening), writes a labeled contact sheet
(full scene row + detail crop row) and copies shots + params JSON into validation/.
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
HARNESS = os.path.join(PILOT, "harness", "godot-harness-p2z30-sun-shadow")
SHOTS = os.path.join(HARNESS, "shots")
VAL = os.path.join(PILOT, "validation", "buildings-p2z30-sun-shadow-engine")
os.makedirs(VAL, exist_ok=True)

KEYS = ["afternoon", "noon", "evening"]
CAPS = ["afternoon  az 27  elev 54", "noon  az 65  elev 72", "evening  az 14  elev 44"]
PW = 512
BAR = 30
DETAIL = (110, 190, 910, 900)  # trees + houses region in 1024 canvas


def font(sz):
    for name in ["arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            continue
    return ImageFont.load_default()


f_title = font(20)
f_label = font(18)
f_small = font(14)

shots = []
for k in KEYS:
    p = os.path.join(SHOTS, f"p2z30-sun-{k}.png")
    shots.append(Image.open(p).convert("RGB"))

dw = round(PW * (DETAIL[3] - DETAIL[1]) / (DETAIL[2] - DETAIL[0]))
detail_h = dw + BAR

W = PW * 3
H = BAR + PW + BAR + detail_h + 44
sheet = Image.new("RGB", (W, H), (24, 24, 26))
d = ImageDraw.Draw(sheet)
d.text((14, 10), "MONSTER MAP-PILOT-05  p2z30  one global sun -> Godot procedural shadows (trees / forest / bush / rock / houses)", fill=(238, 238, 230), font=f_title)

for i, (sh, cap) in enumerate(zip(shots, CAPS)):
    x = i * PW
    full = sh.resize((PW, PW), Image.LANCZOS)
    sheet.paste(full, (x, BAR))
    d.rectangle([x, BAR, x + PW - 1, BAR + BAR], fill=(36, 36, 40))
    d.text((x + 10, BAR + 5), cap, fill=(255, 230, 160), font=f_label)
    y2 = BAR + PW + BAR
    crop = sh.crop(DETAIL).resize((PW, dw), Image.LANCZOS)
    sheet.paste(crop, (x, y2))
    d.rectangle([x, y2, x + PW - 1, y2 + BAR], fill=(36, 36, 40))
    d.text((x + 10, y2 + 5), "detail crop (same sun params)", fill=(210, 220, 235), font=f_small)

d.text((14, H - 34), "No baked / pre-projected shadow textures: sprite_sun_shadow samples each sprite's own alpha; hero_sun_shadow uses the same sun_dir * length. CANDIDATE probe.", fill=(190, 190, 190), font=f_small)
out = os.path.join(VAL, "p2z30-sun-compare.png")
sheet.save(out)
print("sheet", out, sheet.size)

for k in KEYS:
    shutil.copy2(os.path.join(SHOTS, f"p2z30-sun-{k}.png"), os.path.join(VAL, f"p2z30-sun-{k}.png"))
shutil.copy2(os.path.join(SHOTS, "p2z30-sun-params.json"), os.path.join(VAL, "p2z30-sun-params.json"))
print("archived to", VAL)