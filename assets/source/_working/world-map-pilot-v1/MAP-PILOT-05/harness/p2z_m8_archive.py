# -*- coding: utf-8 -*-
"""p2z 河岸带探针（CANDIDATE / PROPOSED）：给水陆之间加一圈窄的湿泥→砂砾岸带 + 收窄水缘 + 极淡浅色水线。

只改 `stitch.gdshader` 水路段落；不新增贴图（复用 water_detail.png 的低频 R 通道做大尺度斑驳、detail_soil 做颗粒）。
- 水陆覆盖由旧的 wa（72 世界 px 宽的模糊过渡）收窄为 smoothstep(0.30, 0.70, wa_raw)（约 44 世界 px）；
- 岸带 bank_band = smoothstep(0.03,0.22,wa) × (1 − smoothstep(0.36,0.62,wa))，再乘 0.35+0.65·smoothstep(0.28,0.62,bpos) 断续；
  颜色由内（靠水，wa 高）深湿泥 → 外（靠草）砂砾/干泥，各乘土质细节颗粒 grain；
- 水线 rim = smoothstep(0.55,0.63,wa)×(1−smoothstep(0.66,0.80,wa)) × (0.30+0.70·smoothstep(0.40,0.62,bpos))，mix 0.17 → (0.70,0.79,0.80)。
v1：岸带 0.04–0.24 / 0.34–0.58，斑驳 0.55+0.45，rim 0.56–0.66 / 0.70–0.84 ×0.22 → 窄河段像等宽描边；v2（定稿）见上。
harness `D:\\kudi-godot\\map-pilot05-p2z-m8-harness`（p2y 拷贝，仅改 ROOT/前缀与 stitch.gdshader 水面段）。

归档：截图、总览/近景拼图、p2y/p2z/demo 对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2z-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2y-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2z-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2z-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2z-{k}.png"), os.path.join(OUT, f"m8-p2z-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2z-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2z-overview-sheet.png",
      "p2z river-bank band (narrow wet-mud -> sand band + crisp waterline + faint pale rim) — overview")
stack([os.path.join(OUT, f"m8-p2z-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2z-maxzoom-sheet.png", "p2z river-bank band — max zoom-in")


def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


# ---- 三栏对照：p2y（岸线模糊）/ p2z（岸带 + 水线）/ demo 河岸 ----
BOX = (0, 170, 360, 400)
aV = Image.open(os.path.join(OLD, "m8-p2y-river-bank.png")).convert("RGB").crop(BOX)
bV = Image.open(os.path.join(OUT, "m8-p2z-river-bank.png")).convert("RGB").crop(BOX)
SC = 1.6
aV = aV.resize((int(aV.width * SC), int(aV.height * SC)), Image.LANCZOS)
bV = bV.resize((int(bV.width * SC), int(bV.height * SC)), Image.LANCZOS)
panels = [("p2y 上一轮（水陆模糊过渡）", aV), ("p2z 本轮（湿泥->砂砾岸带 + 收窄水缘 + 淡色水线）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((700, 430, 900, 600))
    d = d.resize((bV.height, bV.height), Image.LANCZOS)
    panels.append(("demo 参考（河岸：草近水 + 零散浅色岸石/芦苇）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2z-vs-p2y-bank-compare.png"))

# ---- 实测 ----
luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2y-{k}.png")); b = arr(os.path.join(OUT, f"m8-p2z-{k}.png"))
    d = luma(b) - luma(a); ad = np.abs(d)
    luma_check[k] = {"diff_mean": round(float(d.mean()), 4), "abs_mean": round(float(ad.mean()), 4),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_absdiff_gt_0.02": int((ad > 0.02).sum()), "px_absdiff_gt_0.05": int((ad > 0.05).sum())}

stats = {"schema": "p2z-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "河岸带探针 p2z：stitch.gdshader 水路段落内加程序化岸带（不新增贴图）——水陆覆盖由 wa 收窄为 smoothstep(0.30,0.70,wa)；"
                  "岸带 bank_band = smoothstep(0.03,0.22,wa)×(1−smoothstep(0.36,0.62,wa)) × (0.35+0.65·smoothstep(0.28,0.62,bpos))（断续）；"
                  "颜色 wet_mud (0.365,0.330,0.245) × (0.55+0.45·grain) 到 sand (0.575,0.515,0.385) × (0.60+0.40·grain)，"
                  "wetw = smoothstep(0.10,0.34,wa)；（grain=土质细节归一化亮度；bpos=water_detail.r 按 water_tile×1.75 大尺度采样）；"
                  "水线 rim = smoothstep(0.55,0.63,wa)×(1−smoothstep(0.66,0.80,wa)) × (0.30+0.70·smoothstep(0.40,0.62,bpos))，mix 0.17 → (0.70,0.79,0.80)；"
                  "p2y 水纹起伏/亮区/碎光/岸影/浅滩提亮、水色常量、water_mask、阴影/路网/农田/地形/精灵全部不变。",
         "proposal": "参数为 p2z v2 定稿探针初值（PROPOSED 待真人美术定版）。",
         "rejected_variants": "v1：bank_band 0.04–0.24 / 1−smoothstep(0.34,0.58)、斑驳 0.55+0.45、wet_mud (0.335,0.300,0.222)、rim smoothstep(0.56,0.66)×(1−smoothstep(0.70,0.84)) ×0.22 → 窄河段整圈像等宽描边、水线偏亮；v2 定稿见上。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2z-m8-harness (copy of p2y-m8; + ROOT/shot prefix; stitch.gdshader water block)",
         "harness_snapshot": "harness/godot-harness-p2z-m8/",
         "layout_source": "同 p2r–p2y（未改，862 节点）",
         "placed": 862, "texture_mem_bytes": 107657728,
         "draw_calls": {"map-fit": 1600, "out-2x": 416, "village": 113, "village-wide": 491, "field-upper": 106, "river-bank": 160},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.767, "village": 6.733, "village-wide": 6.700, "field-upper": 6.667, "river-bank": 6.667},
         "bank_params": {"water_alpha_smoothstep": [0.30, 0.70], "band": [[0.03, 0.22], [0.36, 0.62]],
                         "band_patch": [0.35, 0.65, [0.28, 0.62]], "bpos_tile_mult": 1.75,
                         "wet_mud": [0.365, 0.330, 0.245], "wet_mud_grain": [0.55, 0.45],
                         "sand": [0.575, 0.515, 0.385], "sand_grain": [0.60, 0.40],
                         "wetw_smoothstep": [0.10, 0.34],
                         "rim": [[0.55, 0.63], [0.66, 0.80]], "rim_patch": [0.30, 0.70, [0.40, 0.62]],
                         "rim_mix": 0.17, "rim_color": [0.70, 0.79, 0.80]},
         "luma_check_vs_p2y": luma_check,
         "open_items": "岸带只按 mask 覆盖度 wa 取环带，未区分受光/背光岸；岸带宽度/颜色/断续为探针初值 PROPOSED 待真人美术定版；"
                       "岸边装饰物（芦苇加密、岸石、浅滩碎石、倒木）未做；岸坡裸土滩地口径、跨河桥/渡口占位、土路辙印、农田垄向、聚落真实房屋仍为 OPEN。"}
json.dump(stats, open(os.path.join(OUT, "p2z-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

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