# -*- coding: utf-8 -*-
"""p2z31: build comparison sheets, quantitative stats, and archive validation outputs."""
import json
import os
import shutil
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.dirname(HERE)
HARNESS = os.path.join(PILOT, "harness", "godot-harness-p2z31-sun-shadow-water-overlap")
SHOTS = os.path.join(HARNESS, "shots")
VAL = os.path.join(PILOT, "validation", "buildings-p2z31-sun-shadow-water-overlap")
os.makedirs(VAL, exist_ok=True)


def font(sz):
    for name in ["arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"]:
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            continue
    return ImageFont.load_default()


f_title = font(20)
f_label = font(17)
f_small = font(13)


def load(name):
    return Image.open(os.path.join(SHOTS, name)).convert("RGB")


naive = load("p2z31-naive-afternoon.png")
unified = load("p2z31-unified-afternoon.png")
wateroff = load("p2z31-unified-afternoon-wateroff.png")
evening = load("p2z31-unified-evening.png")
ov_naive = load("p2z31-overlap-naive.png")
ov_unified = load("p2z31-overlap-unified.png")

# --- quantitative checks ---
mask = Image.open(os.path.join(HARNESS, "textures", "water_mask_1024.png")).convert("L")
diff = ImageChops.difference(unified, wateroff)
px, mp = diff.load(), mask.load()
water_changed = 0
water_max = 0.0
for y in range(1024):
    for x in range(1024):
        if mp[x, y] > 60:
            v = sum(px[x, y]) / 3.0
            if v > 1.0:
                water_changed += 1
            if v > water_max:
                water_max = v


def lum(im, box):
    c = im.crop(box)
    data = list(c.get_flattened_data()) if hasattr(c, "get_flattened_data") else list(c.getdata())
    return round(sum((r + g + b) / 3.0 for r, g, b in data) / len(data), 1)


def dark_count(im, box, thr=45):
    c = im.crop(box)
    data = list(c.get_flattened_data()) if hasattr(c, "get_flattened_data") else list(c.getdata())
    return sum(1 for r, g, b in data if (r + g + b) / 3.0 < thr)


stress_box = (200, 250, 600, 450)
stats = {
    "probe": "p2z31-sun-shadow-water-overlap",
    "status": "CANDIDATE",
    "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan 1024x1024 window",
    "water_cut": {
        "water_pixels_changed_vs_wateroff": water_changed,
        "max_mean_channel_diff": round(water_max, 1),
        "note": "unified-afternoon vs unified-afternoon-wateroff, only where water_mask > 60",
    },
    "overlap_soft_cap": {
        "stress_region": list(stress_box),
        "naive_mean_luminance": lum(ov_naive, stress_box),
        "unified_mean_luminance": lum(ov_unified, stress_box),
        "naive_dark_px_lt45": dark_count(ov_naive, stress_box),
        "unified_dark_px_lt45": dark_count(ov_unified, stress_box),
        "note": "3 forest clusters + 3 broadleaf trees packed along the light direction; naive = per-layer blend_mul, unified = additive coverage + soft cap",
    },
}
json.dump(stats, open(os.path.join(VAL, "p2z31-metrics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False, indent=2))

# --- zoom sheets ---
def zoom_pair(a, b, box, out_name, cap_a, cap_b, z=2):
    w = (box[2] - box[0]) * z
    h = (box[3] - box[1]) * z
    bar = 28
    sheet = Image.new("RGB", (w * 2, h + bar), (24, 24, 26))
    d = ImageDraw.Draw(sheet)
    sheet.paste(a.crop(box).resize((w, h), Image.LANCZOS), (0, bar))
    sheet.paste(b.crop(box).resize((w, h), Image.LANCZOS), (w, bar))
    d.text((10, 6), cap_a, fill=(255, 230, 160), font=f_small)
    d.text((w + 10, 6), cap_b, fill=(180, 240, 180), font=f_small)
    sheet.save(os.path.join(VAL, out_name))
    return sheet


water_pair = zoom_pair(wateroff, unified, (650, 600, 900, 850), "p2z31-water-cut-zoom.png",
                       "water cut OFF: shadow spills onto river", "water cut ON: shadow stops at bank", z=2)
ov_pair = zoom_pair(ov_naive, ov_unified, (180, 240, 660, 470), "p2z31-overlap-compare.png",
                    "naive per-layer blend_mul: dense overlaps go near-black",
                    "unified buffer + soft cap: texture stays readable", z=1)

# --- main comparison sheet (3 x 2 grid of 512 panels) ---
PW = 512
BAR = 30
HROW = PW + BAR
W = PW * 3
H = 44 + HROW * 2
sheet = Image.new("RGB", (W, H), (24, 24, 26))
d = ImageDraw.Draw(sheet)
d.text((14, 10), "MONSTER MAP-PILOT-05  p2z31  engine shadow pipeline: water-mask cut + overlap soft cap (CANDIDATE)", fill=(238, 238, 230), font=f_title)


def panel(im, col, row, label, crop=None, fit_crop=None):
    x = col * PW
    y = 44 + row * HROW
    sheet.paste(im.resize((PW, PW), Image.LANCZOS), (x, y))
    d.rectangle([x, y, x + PW - 1, y + BAR], fill=(36, 36, 40))
    d.text((x + 10, y + 6), label, fill=(255, 230, 160), font=f_label)


def panel_crop(im, col, row, label, box):
    x = col * PW
    y = 44 + row * HROW
    d.rectangle([x, y, x + PW - 1, y + HROW - 1], fill=(30, 30, 33))
    sub = im.crop(box)
    sc = min(PW / sub.width, (HROW - BAR) / sub.height)
    sub = sub.resize((int(sub.width * sc), int(sub.height * sc)), Image.LANCZOS)
    sheet.paste(sub, (x + (PW - sub.width) // 2, y + BAR + (HROW - BAR - sub.height) // 2))
    d.rectangle([x, y, x + PW - 1, y + BAR], fill=(36, 36, 40))
    d.text((x + 10, y + 6), label, fill=(255, 230, 160), font=f_label)


panel(naive, 0, 0, "naive afternoon: p2z30 per-layer blend_mul")
panel(wateroff, 1, 0, "unified afternoon: soft cap only (water cut OFF)")
panel(unified, 2, 0, "unified afternoon: soft cap + water cut ON")
panel_crop(ov_naive, 0, 1, "overlap stress (naive multiply)", (180, 240, 660, 470))
panel_crop(ov_unified, 1, 1, "overlap stress (unified soft cap)", (180, 240, 660, 470))
panel_crop(unified, 2, 1, "unified evening az14 elev44 (water cut ON)", (560, 240, 1024, 900))

sheet.save(os.path.join(VAL, "p2z31-compare.png"))
print("sheet", sheet.size)

# --- archive raw shots ---
for fn in ["p2z31-naive-afternoon.png", "p2z31-unified-afternoon-wateroff.png", "p2z31-unified-afternoon.png",
           "p2z31-unified-evening.png", "p2z31-overlap-naive.png", "p2z31-overlap-unified.png"]:
    shutil.copy2(os.path.join(SHOTS, fn), os.path.join(VAL, fn))
print("archived to", VAL)