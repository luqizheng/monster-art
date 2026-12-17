# -*- coding: utf-8 -*-
"""p2y 水面材质探针（CANDIDATE / PROPOSED）：给水面加可平铺的程序化水纹细节（读作水体，不再像塑料带）。

- 新贴图 `textures/water_detail.png`（256×256，随机整数波矢平面波叠加 → 天然无缝；`harness/m8_water_detail.py`）：
  R 柔和低频起伏、G 大块柔和亮区（水光斑）、B 稀疏柔和碎亮斑。
- `stitch.gdshader` 水路段落改写：R 起伏 ±8%（深水更明显）· G 亮区 mix 0.12 · B 碎光 mix 0.18 · 贴岸水色 ×0.94（岸影）·
  浅滩提亮（同前）；水色 water_shallow/deep 与水面 mask 不变。参数对照过程：v1 细脊状 caustic 线像电路板（弃用），
  v2 亮点过密像撒糖（glint 0.50），v3 定稿（glint 0.18、bank 0.06、ripple 0.16、sheen 0.12）。
- harness `D:\\kudi-godot\\map-pilot05-p2y-m8-harness`（p2x 拷贝 + water_detail.png/meta + stitch/main 改写）。

归档：截图、总览/近景拼图、p2x/p2y/demo 对照、水纹贴图离线对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2y-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2x-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2y-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2y-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2y-{k}.png"), os.path.join(OUT, f"m8-p2y-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2y-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2y-overview-sheet.png",
      "p2y water material (procedural tileable water detail: soft ripple + broad sheen + sparse glints + bank shade) — overview")
stack([os.path.join(OUT, f"m8-p2y-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2y-maxzoom-sheet.png", "p2y water material — max zoom-in")


def arr(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


# ---- 三栏对照：p2x（纯色水）/ p2y（水纹细节）/ demo 河面 ----
BOX = (0, 150, 330, 400)
aV = Image.open(os.path.join(OLD, "m8-p2x-river-bank.png")).convert("RGB").crop(BOX)
bV = Image.open(os.path.join(OUT, "m8-p2y-river-bank.png")).convert("RGB").crop(BOX)
SC = 2
aV = aV.resize((aV.width * SC, aV.height * SC), Image.LANCZOS)
bV = bV.resize((bV.width * SC, bV.height * SC), Image.LANCZOS)
panels = [("p2x 上一轮（纯色水面 + 极弱正弦）", aV), ("p2y 本轮（水纹细节贴图：起伏/亮区/碎光/岸影）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((700, 430, 900, 600)).resize((bV.height, bV.height), Image.LANCZOS)
    panels.append(("demo 参考（河面：平静蓝灰渐变 + 零星淡亮斑）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2y-vs-p2x-water-compare.png"))

# ---- 水纹贴图离线对照：R / G / B 通道灰阶 + 合成示意 ----
wd = Image.open(os.path.join(SRC, "textures", "water_detail.png")).convert("RGBA")
S = 384
pan = Image.new("RGB", (10 + (S + 10) * 4, S + 40), (24, 24, 24)); dd = ImageDraw.Draw(pan)
labels = ["R: soft low-freq ripple", "G: broad sheen patches", "B: sparse soft glints"]
for i in range(3):
    ch = wd.split()[i].resize((S, S), Image.LANCZOS)
    dd.text((10 + i * (S + 10), 6), labels[i], fill=(240, 240, 240), font=FONT)
    pan.paste(Image.merge("RGB", [ch, ch, ch]), (10 + i * (S + 10), 30))
# 合成示意：按 shader 同式在 1:1 的 256 贴图放大块上叠水色
R = np.asarray(wd.split()[0].resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
G = np.asarray(wd.split()[1].resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
B = np.asarray(wd.split()[2].resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
shallow = np.array([0.373, 0.482, 0.525], np.float32); deep = np.array([0.290, 0.388, 0.424], np.float32)
wcol = deep[None, None, :] * np.ones((S, S, 1), np.float32)
wcol = wcol * (1.0 + (R - 0.5) * 0.16)[..., None]
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
sh = sstep(0.55, 0.95, G)[..., None] * 0.12
wcol = wcol * (1 - sh) + np.array([0.62, 0.74, 0.78], np.float32)[None, None, :] * sh
gl = (sstep(0.25, 0.90, B) * 0.18)[..., None]
wcol = wcol * (1 - gl) + np.array([0.80, 0.87, 0.89], np.float32)[None, None, :] * gl
dd.text((10 + 3 * (S + 10), 6), "composite on deep water (shader formula)", fill=(240, 240, 240), font=FONT)
pan.paste(Image.fromarray((np.clip(wcol, 0, 1) * 255).astype(np.uint8)), (10 + 3 * (S + 10), 30))
pan.save(os.path.join(OUT, "p2y-water-detail-offline.png"))

# ---- 实测数字 ----
luma_check = {}
for k in KEYS:
    a = arr(os.path.join(OLD, f"m8-p2x-{k}.png")); b = arr(os.path.join(OUT, f"m8-p2y-{k}.png"))
    d = luma(b) - luma(a); ad = np.abs(d)
    wm = (a[..., 2] > a[..., 0] + 0.03)
    la = luma(a); lb = luma(b)
    luma_check[k] = {"diff_mean": round(float(d.mean()), 4), "abs_mean": round(float(ad.mean()), 4),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_absdiff_gt_0.02": int((ad > 0.02).sum()),
                     "water_like_px": int(wm.sum()),
                     "water_mean_rgb_p2x": [round(float(v), 3) for v in a[wm].mean(0)],
                     "water_mean_rgb_p2y": [round(float(v), 3) for v in b[wm].mean(0)],
                     "water_luma_p5_p50_p95_p2x": [round(float(v), 3) for v in np.percentile(la[wm], [5, 50, 95])],
                     "water_luma_p5_p50_p95_p2y": [round(float(v), 3) for v in np.percentile(lb[wm], [5, 50, 95])]}

wdm = json.load(open(os.path.join(SRC, "textures", "water_detail-meta.json"), encoding="utf-8"))
stats = {"schema": "p2y-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "水面材质探针 p2y：给水面加可平铺程序化水纹细节（textures/water_detail.png，256×256 无缝；R 柔和低频起伏 / G 大块柔和亮区 / B 稀疏柔和碎亮斑），"
                  "stitch.gdshader 水路段落按世界坐标采样该贴图：R 起伏 ×(1±0.08·深水权重) · G 亮区 mix 0.12 → (0.62,0.74,0.78) · B 碎光 mix 0.18 → (0.80,0.87,0.89) · "
                  "贴岸水色 ×(1−0.06·bank)（岸影）· 浅滩提亮同前；水色 water_shallow/deep、water_mask、水面遮罩、投影裁影与其余图层全部不变。",
         "proposal": "水纹贴图为程序化生成（harness/m8_water_detail.py，seed 20261217），参数为探针初值 PROPOSED 待真人美术定版。",
         "rejected_variants": "v1 细脊状 caustic 线 + 高频亮点：像电路板纹路，弃用；v2 宽缓版但 glint mix 0.50：白色亮点过密像撒糖；v3 定稿 glint 0.18 / bank 0.06 / ripple 0.16 / sheen 0.12。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2y-m8-harness (copy of p2x-m8; + textures/water_detail.png & meta; stitch.gdshader water block; main.gd loads water_detail + water_tile)",
         "harness_snapshot": "harness/godot-harness-p2y-m8/",
         "layout_source": "同 p2r–p2x（未改，862 节点）",
         "placed": 862, "texture_mem_bytes": 107657728,
         "draw_calls": {"map-fit": 1600, "out-2x": 416, "village": 113, "village-wide": 491, "field-upper": 106, "river-bank": 160},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.733, "village": 6.700, "village-wide": 6.500, "field-upper": 6.733, "river-bank": 6.733},
         "water_params": {"water_detail": wdm, "water_tile": [256.0, 256.0],
                          "ripple_amp": 0.16, "ripple_deep_weight": [0.5, 0.5],
                          "sheen_mix": 0.12, "sheen_color": [0.62, 0.74, 0.78], "sheen_smoothstep": [0.55, 0.95],
                          "glint_mix": 0.18, "glint_color": [0.80, 0.87, 0.89], "glint_smoothstep": [0.25, 0.90],
                          "bank_darken": 0.06, "bank_smoothstep": [[0.45, 0.88], [0.92, 1.0]],
                          "shore_lighten": 0.55, "shore_color": [0.403, 0.521, 0.567], "shore_smoothstep": [0.0, 0.22],
                          "water_shallow": [0.373, 0.482, 0.525], "water_deep": [0.290, 0.388, 0.424],
                          "demo_water_reference": {"mean_rgb": [0.335, 0.441, 0.481], "luma_p5_p50_p95": [0.31, 0.426, 0.492], "px": 59184}},
         "luma_check_vs_p2x": luma_check,
         "open_items": "水纹贴图为程序化噪声，不是手绘/实拍水体；无流向（不随河道方向拉伸水纹），无波纹动画/反光高光方向；water_tile 256、各权重为探针初值 PROPOSED 待真人美术定版；"
                       "岸坡裸土滩地、土路辙印、农田垄向、聚落真实房屋（建筑套件 P0）仍为 OPEN。"}
json.dump(stats, open(os.path.join(OUT, "p2y-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))
sids = list(meta.keys())
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json", "shadow-overlap-atten.json",
           "water_detail.png", "water_detail-meta.json"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
print("river-bank:", json.dumps(luma_check["river-bank"], ensure_ascii=False))
print("field-upper:", json.dumps(luma_check["field-upper"], ensure_ascii=False))