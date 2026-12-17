# -*- coding: utf-8 -*-
"""p2z4 跨河桥/渡口占位探针 v2（CANDIDATE / PROPOSED）：在 p2z3 之上重做木板桥面观感——横向细木板（低对比）+ 逐板深浅 + 纵向边梁 + 水面落影。

- 改动：仅 `stitch.gdshader` 路网段桥面分支（其余水面/岸带/农田/阴影/布局不变）：
  路向同 p2z3（12 向 r=30 二阶矩 + 15° 量化）；木板改细密低对比：`plank = 0.5+0.5*sin(along*0.85 + 0.35*sin(across*0.05+1.3))`（周期 ≈7.4 px）、
  `seam = smoothstep(0.76,0.995,plank)` ×0.20、逐板深浅 `board` 0.60+0.40、木色 `(0.475,0.395,0.275)→(0.615,0.530,0.375)`、
  木纹 ×(0.96+0.04·sin(across·0.29+along·0.17))、纵向边梁 `mix(0.60,1.0,smoothstep(0.08,0.42,wear))` + 外缘 `mix(0.72,1.0,smoothstep(0,0.10,wear))`、
  桥头提亮 `mix(1.06,1.0,smoothstep(0.10,0.30,wa_raw))`；新增桥落影：`col *= 1 - 0.26*wsub*sh_r*(1-rail)*wa`，`sh_r` 为向 (-7,-3.5) 偏移采 road_mask.r。
- 渲染：p2z4 harness（`D:\\kudi-godot\\map-pilot05-p2z4-m8-harness`，p2z3 拷贝，仅换 ROOT/前缀）。

归档：截图、总览/近景拼图、p2z3/p2z4/demo 对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2z4-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2z3-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z4-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z4-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z4-{k}.png"), os.path.join(OUT, f"m8-p2z4-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z4-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z4-overview-sheet.png",
      "p2z4 cross-river bridges (plank deck placeholder replacing yellow road band over water) — overview")
stack([os.path.join(OUT, f"m8-p2z4-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2z4-maxzoom-sheet.png", "p2z4 cross-river bridges — max zoom-in")

# ---- 三栏对照：p2z3（黄路带直接压水面）/ p2z4（木板桥面占位）/ demo 河岸 ----
BOX = (620, 0, 1000, 210)
aV = Image.open(os.path.join(OLD, "m8-p2z3-river-bank.png")).convert("RGB").crop(BOX)
bV = Image.open(os.path.join(OUT, "m8-p2z4-river-bank.png")).convert("RGB").crop(BOX)
SC = 1.8
aV = aV.resize((int(aV.width * SC), int(aV.height * SC)), Image.LANCZOS)
bV = bV.resize((int(bV.width * SC), int(bV.height * SC)), Image.LANCZOS)
panels = [("p2z3 上一轮（p2z3 粗条纹木板）", aV), ("p2z4 本轮（跨河段换木板桥面占位）", bV)]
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
sheet.save(os.path.join(OUT, "p2z4-vs-p2z3-bridge-compare.png"))

# ---- 实测 ----
def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2z3-{k}.png")); b = arr(os.path.join(OUT, f"m8-p2z4-{k}.png"))
    d = luma(b) - luma(a); ad = np.abs(d)
    luma_check[k] = {"diff_mean": round(float(d.mean()), 5), "abs_mean": round(float(ad.mean()), 5),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_absdiff_gt_0.02": int((ad > 0.02).sum()), "px_absdiff_gt_0.05": int((ad > 0.05).sum()),
                     "px_absdiff_gt_0.10": int((ad > 0.10).sum()), "px_absdiff_gt_0.02_frac": round(float((ad > 0.02).mean()), 5)}

stats = {"schema": "p2z4-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "跨河桥/渡口占位探针 v2 p2z4：不改布局/贴图/阴影/水面/岸带，仅重做 stitch.gdshader 路网段桥面分支观感——"
                  "横向细木板（周期 7.4 世界 px、板缝对比 0.20）+ 逐板深浅 + 异向细木纹 + 纵向边梁/外缘压暗 + 桥头提亮 + 水面落影（偏移 7,3.5 采样 road_mask，强度 0.26）。",
         "proposal": "全部为程序化木板占位（非专用素材），木板周期/明暗/木色/边梁/落影参数均 PROPOSED 待真人美术定版；"
                     "桥宽未收窄，无栏杆/桥墩/桥头台阶；渡口未单独区分。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2z4-m8-harness (copy of p2z3-m8; ROOT/prefix only)",
         "harness_snapshot": "harness/godot-harness-p2z4-m8/",
         "placed": 1007, "texture_mem_bytes": 107657728,
         "draw_calls": {"map-fit": 1885, "out-2x": 530, "village": 121, "village-wide": 597, "field-upper": 106, "river-bank": 220},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.667, "village": 6.567, "village-wide": 6.733, "field-upper": 6.467, "river-bank": 6.733},
         "shader_params": {"r_sample_world_px": 30, "theta_quant_step_deg": 15,
                           "plank_freq": 0.85, "plank_period_world_px": 7.4, "plank_wobble": "0.35*sin(across*0.05+1.3)",
                           "seam_smoothstep": [0.76, 0.995], "seam_dark_strength": 0.20,
                           "board_tone": "0.60*board + 0.40*plank, board=0.5+0.5*sin(along*0.11+0.7)",
                           "wood_dark": [0.475, 0.395, 0.275], "wood_light": [0.615, 0.530, 0.375],
                           "wood_grain": "0.96 + 0.04*sin(across*0.29 + along*0.17)",
                           "edge_beam": "mix(0.60, 1.0, smoothstep(0.08, 0.42, wear))",
                           "outer_rim": "mix(0.72, 1.0, smoothstep(0.0, 0.10, wear))",
                           "bridge_head": "mix(1.06, 1.0, smoothstep(0.10, 0.30, wa_raw))",
                           "water_shadow": "0.26*wsub*sh_r*(1-rail)*wa, sh_r=road_mask(w-(7,3.5)), rail=smoothstep(0.20,0.55,ra)"},
         "luma_check_vs_p2z3": luma_check,
         "open_items": "桥宽与路同宽、无栏杆/桥墩/桥头台阶；渡口未单独区分；木板周期/木色/边梁/落影为 PROPOSED 待美术定版；所有 AI 精灵为候选未过真人双审核/法务。"}
json.dump(stats, open(os.path.join(OUT, "p2z4-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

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