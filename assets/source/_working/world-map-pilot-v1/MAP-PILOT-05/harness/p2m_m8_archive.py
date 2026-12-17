# -*- coding: utf-8 -*-
"""L5 农田地块探针（p2m）：农田 mask + shader 作物材质（麦/菜 + 垄行）；引擎截图归档 + 拼图 + 统计 + harness 快照（CANDIDATE / PROPOSED）。

本轮只验证地块 mask 驱动的农田材质（金麦/绿菜 + 垄行软边）；田埂围栏/房屋由建筑套件另接，本轮不造建筑。
"""
import hashlib
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
NEW = r"D:\kudi-godot\map-pilot05-p2m-m8-harness\shots"
OUT = os.path.join(ROOT, "validation", "godot", "p2m-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2m-m8")
FIELD_MASK = os.path.join(ROOT, "M7-STITCH", "validation", "field-mask-2048x1152.png")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "field-upper", "field-lower", "field-wide"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2m-{k}.png"), os.path.join(OUT, f"m8-p2m-{k}.png"))
shutil.copy2(FIELD_MASK, os.path.join(OUT, "field-mask-2048x1152.png"))
shutil.copy2(os.path.join(ROOT, "M7-STITCH", "validation", "field-mask-preview.png"),
             os.path.join(OUT, "field-mask-preview.png"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def stack(files, labels, out_name, title):
    w, h = 1024, 576
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2m-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2m-overview-sheet.png",
      "L5 field probe — overview")
stack([os.path.join(OUT, f"m8-p2m-{k}.png") for k in ["field-upper", "field-lower", "field-wide"]],
      ["max zoom-in: upper cluster", "max zoom-in: lower cluster", "zoom 0.5: field clusters"],
      "m8-p2m-maxzoom-sheet.png", "L5 field probe — max zoom-in")

stats = {"schema": "p2m-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "L5 field probe: verify plot-mask-driven crop material (wheat/green crop + ridge rows) and soft edge blend in-engine; fences/fieldsheds/buildings are out of scope (building kit separately).",
         "proposal": "Independent field mask (R=field coverage soft, G=crop type 0 wheat -> 1 green crop) layered above road; crop color mixes wheat<->green by type; ridge rows + low-freq mottling; edges blend by coverage.",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2m-m8-harness (copy of p2l-m8; field mask + field blend added to stitch shader)",
         "harness_snapshot": "harness/godot-harness-p2m-m8/",
         "field_mask_source": "harness/m7_field_mask.py (seed 20261228, 2048x1152 base; world 4096x2304)",
         "palette_ref_demo": {"note": "demo 抽样：金麦 H≈38-43 S≈0.55-0.65 V≈0.7-0.9；绿菜 H≈80-88；仅调色起点，待美术定版"},
         "field_params": {"field_wheat": [0.824, 0.643, 0.302], "field_green": [0.431, 0.518, 0.235],
                          "plot_count": 8, "soft_edge_base_px": 9.0,
                          "crop_type_channel": "mask G 0 wheat -> 1 green crop"},
         "layout_source": "D:/kudi-godot/map-pilot05-p2j-m8-harness/forest-layout.json (P2j, 770 sprites); layout unchanged",
         "placed": 770, "texture_mem_bytes": 106032128,
         "draw_calls": {"map-fit": 1541, "out-2x": 384, "field-upper": 165, "field-lower": 98, "field-wide": 442},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.667, "field-upper": 6.567, "field-lower": 6.600, "field-wide": 6.667},
         "textures": {"field-mask-2048x1152.png": {"size": list(Image.open(FIELD_MASK).size),
                     "bytes": os.path.getsize(FIELD_MASK), "sha256": sha(FIELD_MASK)}},
         "open_items": "正式农田分区须接模拟层/地理数据，不在画面层自行决定作物配比与田块边界；作物色板/垄行方向/田埂围栏/收割季节变体待美术定版；聚落房屋由建筑模块套件另接；既有森林布局未避让农田（树/灌木压田内），正式分区接入后由分布层避让；当前田块位置与配比为占位探针。"}
json.dump(stats, open(os.path.join(OUT, "p2m-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader"]:
    shutil.copy2(os.path.join(r"D:\kudi-godot\map-pilot05-p2m-m8-harness", fn), os.path.join(SNAP, fn))
shutil.copy2(FIELD_MASK, os.path.join(SNAP, "field-mask-2048x1152.png"))

print("archived", sorted(os.listdir(OUT)))
