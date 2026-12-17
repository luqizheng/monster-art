# -*- coding: utf-8 -*-
"""p2z3 跨河桥/渡口占位探针（CANDIDATE / PROPOSED）：在 p2z2 之上，把路压水面的路段换成木板桥面。

- 改动：仅 `stitch.gdshader` 路网段新增 `wsub` 桥面分支（其余水面/岸带/农田/阴影/布局不变）：
  按 road_mask.r 圆周 12 点采样二阶矩求路向 → 量化 15° 步进锁定同桥段木板方向 →
  `plank = 0.5 + 0.5*sin(along*0.42 + 0.5*sin(across*0.05))` 沿路向木板条 + `seam` 板缝 +
  木色 `(0.43,0.32,0.20)→(0.64,0.51,0.33)` + `edge_dark` 两侧深色边梁。
- 渲染：p2z3 harness（`D:\\kudi-godot\\map-pilot05-p2z3-m8-harness`，p2z2 拷贝，仅换 ROOT/前缀）。

归档：截图、总览/近景拼图、p2z2/p2z3/demo 对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2z3-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z2-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z3-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z3-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z3-{k}.png"), os.path.join(OUT, f"m8-p2z3-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z3-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z3-overview-sheet.png",
      "p2z3 cross-river bridges (plank deck placeholder replacing yellow road band over water) — overview")
stack([os.path.join(OUT, f"m8-p2z3-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2z3-maxzoom-sheet.png", "p2z3 cross-river bridges — max zoom-in")

# ---- 三栏对照：p2z2（黄路带直接压水面）/ p2z3（木板桥面占位）/ demo 河岸 ----
BOX = (620, 0, 1000, 210)
aV = Image.open(os.path.join(OLD, "m8-p2z2-river-bank.png")).convert("RGB").crop(BOX)
bV = Image.open(os.path.join(OUT, "m8-p2z3-river-bank.png")).convert("RGB").crop(BOX)
SC = 1.8
aV = aV.resize((int(aV.width * SC), int(aV.height * SC)), Image.LANCZOS)
bV = bV.resize((int(bV.width * SC), int(bV.height * SC)), Image.LANCZOS)
panels = [("p2z2 上一轮（黄路带直接压在水面上）", aV), ("p2z3 本轮（跨河段换木板桥面占位）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((700, 430, 900, 600)).resize((bV.height, bV.height), Image.LANCZOS)
    panels.append(("demo 参考（河岸/过河结构）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2z3-vs-p2z2-bridge-compare.png"))

# ---- 实测 ----
def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z2-{k}.png")); b = arr(os.path.join(OUT, f"m8-p2z3-{k}.png"))
    d = luma(b) - luma(a); ad = np.abs(d)
    luma_check[k] = {"diff_mean": round(float(d.mean()), 5), "abs_mean": round(float(ad.mean()), 5),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_absdiff_gt_0.02": int((ad > 0.02).sum()), "px_absdiff_gt_0.05": int((ad > 0.05).sum()),
                     "px_absdiff_gt_0.10": int((ad > 0.10).sum()), "px_absdiff_gt_0.02_frac": round(float((ad > 0.02).mean()), 5)}

stats = {"schema": "p2z3-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "跨河桥/渡口占位探针 p2z3：不改布局/贴图/阴影/水面/岸带，仅 stitch.gdshader 路网段新增桥面分支——"
                  "road_mask.r 圆周 12 点二阶矩求路切线，量化 15° 步进锁定同桥段方向，沿路向木板条纹 + 板缝 + 深色边梁；"
                  "触发条件 wsub=smoothstep(0.10,0.38,wa_raw) 且 ra>0.001。",
         "proposal": "桥面为程序化木板占位（非专用素材）：木板周期 2π/0.42≈15 世界 px、木色 (0.43,0.32,0.20)→(0.64,0.51,0.33)、"
                     "板缝强度 0.38、边梁 0.50–1.0、方向量化步长 15°、采样半径 30 世界 px——全部 PROPOSED 待真人美术定版；"
                     "不含栏杆/桥墩/桥头过渡；渡口未单独区分。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2z3-m8-harness (copy of p2z2-m8; ROOT/prefix only)",
         "harness_snapshot": "harness/godot-harness-p2z3-m8/",
         "placed": 1007, "texture_mem_bytes": 107657728,
         "draw_calls": {"map-fit": 1885, "out-2x": 530, "village": 121, "village-wide": 597, "field-upper": 106, "river-bank": 220},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.667, "village": 6.567, "village-wide": 6.733, "field-upper": 6.467, "river-bank": 6.733},
         "shader_params": {"r_sample_world_px": 30, "theta_quant_step_deg": 15,
                           "plank_freq": 0.42, "plank_wobble_amp": 0.5, "plank_wobble_freq_across": 0.05,
                           "seam_smoothstep": [0.86, 0.99], "seam_dark_strength": 0.38,
                           "wood_dark": [0.43, 0.32, 0.20], "wood_light": [0.64, 0.51, 0.33],
                           "wood_grain": "0.96 + 0.04*sin(across*0.33 + along*0.19)",
                           "edge_dark": "mix(0.50, 1.0, smoothstep(0.10, 0.50, wear))",
                           "wsub": "smoothstep(0.10, 0.38, wa_raw)"},
         "luma_check_vs_p2z2": luma_check,
         "open_items": "桥面风格（纯木板/带栏杆/与渡口区分）与颜色、木板密度为 PROPOSED；渡口未做；桥头/岸边衔接无渐变；"
                       "岸带/水材/岸边装饰参数仍为前轮 PROPOSED 待美术定版；所有 AI 精灵为候选未过真人双审核/法务。"}
json.dump(stats, open(os.path.join(OUT, "p2z3-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))
sids = list(meta.keys())
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json", "shadow-overlap-atten.json",
           "water_detail.png", "water_detail-meta.json", "water_detail_preview.png"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
for k in KEYS:
    print(k, json.dumps(luma_check[k], ensure_ascii=False))