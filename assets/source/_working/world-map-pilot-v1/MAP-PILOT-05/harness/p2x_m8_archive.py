# -*- coding: utf-8 -*-
"""p2x 阴影口径探针第五轮（CANDIDATE / PROPOSED）：树冠剪影投影「叶簇边缘细节」。

p2v/p2w 的剪影投影 σ=0.14×冠幅 + smoothstep(0.22,0.95)：模糊核比叶簇还大，影子读作光滑蛋形（p2w 遗留 OPEN）。
p2x 只改软硬两个参数：σ 0.14 → 0.10×冠幅、smoothstep (0.22,0.95) → (0.24,0.90)。几何（剪切 0.62h/0.21h、压扁 0.72、
对齐 (0.34,0.10)×冠幅）、尾淡 40%、flip 镜像、重叠软上限（沿用 p2w 的 shadow-overlap-atten.json）、tint、z=1、
水面裁影、灌木/碎石/芦苇平台暗斑全部不变。参数阶梯（σ .14 / .10 / .085 / .06）见 p2x-sigma-ladder-offline.png。

归档：截图、总览/近景拼图、p2w/p2x 对照、σ 阶梯、统计与 harness 快照入库。
"""
import importlib.util
import json
import os
import shutil
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2x-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2w-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2x-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2x-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2x-{k}.png"), os.path.join(OUT, f"m8-p2x-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2x-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2x-overview-sheet.png",
      "p2x shadow (p2w + leaf-clump edge detail: sigma 0.14->0.10 crown, smoothstep 0.22/0.95->0.24/0.90) — overview")
stack([os.path.join(OUT, f"m8-p2x-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2x-maxzoom-sheet.png", "p2x shadow — max zoom-in")


def luma(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


# ---- 三栏对照：p2w / p2x / demo（village 近景裁剪，30.4° 视觉最接近 demo 的单株） ----
BOX_V = (700, 330, 940, 560)
aV = Image.open(os.path.join(OLD, "m8-p2w-village.png")).convert("RGB").crop(BOX_V)
bV = Image.open(os.path.join(OUT, "m8-p2x-village.png")).convert("RGB").crop(BOX_V)
SC = 2
aV = aV.resize((aV.width * SC, aV.height * SC), Image.LANCZOS)
bV = bV.resize((bV.width * SC, bV.height * SC), Image.LANCZOS)
panels = [("p2w 上一轮（sig .14 / ss .22-.95 光滑蛋形）", aV), ("p2x 本轮（sig .10 / ss .24-.90 叶簇边缘）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((1000, 360, 1180, 540)).resize((bV.height, bV.height), Image.LANCZOS)
    panels.append(("demo 参考（孤立树，软圆落影）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2x-vs-p2w-shadow-compare.png"))

# ---- σ 阶梯离线对照（同一段代码 m8_shadow_crown_p2x.build，只换 σ/ss；以 broadleaf-3q-c 与林团 3q-c 为例） ----
spec = importlib.util.spec_from_file_location("crown_p2x", os.path.join(os.path.dirname(os.path.abspath(__file__)), "m8_shadow_crown_p2x.py"))
CP = importlib.util.module_from_spec(spec); spec.loader.exec_module(CP)
tmp = tempfile.mkdtemp(prefix="p2x_ladder_")
CP.DEST_DIR = tmp
LAD = [("sig .14 ss .22-.95 (p2w)", 0.14, 0.22, 0.95), ("sig .10 ss .24-.90 (p2x)", 0.10, 0.24, 0.90),
       ("sig .085 ss .30-.86", 0.085, 0.30, 0.86), ("sig .06 ss .35-.75 (偏硬)", 0.06, 0.35, 0.75)]
rows = []
for label, sf, e0, e1 in LAD:
    ims = []
    for sid in ["l3-tree-broadleaf-3q-c", "l3-forest-cluster-3q-c"]:
        fn, ax, ay = CP.SPRITES[sid]
        CP.build(sid, fn, ax, ay, flip=False, sigma_f=sf, e0=e0, e1=e1)
        a = np.asarray(Image.open(os.path.join(tmp, f"shadow-crown-{sid}.png")))[..., 3]
        g = Image.fromarray(np.stack([a, a, a], -1))
        k = 2 if sid != "l3-forest-cluster-3q-c" else 1
        ims.append(g.resize((g.width * k, g.height * k), Image.LANCZOS))
    rows.append((label, ims))
W = max(sum(i.width for i in ims) + 8 * (len(ims) + 1) for _, ims in rows) + 10
H = sum(max(i.height for i in ims) + 26 for _, ims in rows) + 10
lad = Image.new("RGB", (W, H), (24, 24, 24)); dd = ImageDraw.Draw(lad); y = 4
for label, ims in rows:
    dd.text((6, y), label, fill=(240, 240, 240), font=FONT); y += 18
    x = 6
    for im in ims:
        lad.paste(im, (x, y)); x += im.width + 8
    y += max(i.height for i in ims) + 8
lad.save(os.path.join(OUT, "p2x-sigma-ladder-offline.png"))
shutil.rmtree(tmp, ignore_errors=True)

# ---- 实测数字 ----
luma_check = {}
for k in KEYS:
    la = luma(os.path.join(OLD, f"m8-p2w-{k}.png")); lb = luma(os.path.join(OUT, f"m8-p2x-{k}.png"))
    d = lb - la
    luma_check[k] = {"p2w_min": round(float(la.min()), 3), "p2x_min": round(float(lb.min()), 3),
                     "p2w_p1": round(float(np.percentile(la, 1)), 3), "p2x_p1": round(float(np.percentile(lb, 1)), 3),
                     "diff_mean": round(float(d.mean()), 4), "abs_mean": round(float(np.abs(d).mean()), 4),
                     "diff_max_brighter": round(float(d.max()), 3), "diff_max_darker": round(float(d.min()), 3),
                     "px_brighter_gt_0.03": int((d > 0.03).sum()), "px_darker_gt_0.03": int((d < -0.03).sum())}

params = json.load(open(os.path.join(SRC, "textures", "shadow-crown-params-p2x.json"), encoding="utf-8"))
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))

stats = {"schema": "p2x-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "阴影口径探针 p2x：树冠剪影投影加「叶簇边缘细节」——只改软硬两参数 σ 0.14→0.10×冠幅、smoothstep(0.22,0.95)→(0.24,0.90)；"
                  "几何（剪切 0.62h/0.21h、压扁 0.72、对齐 (0.34,0.10)×冠幅）、尾淡 40%、flip 镜像（正常+镜像共 10 张贴图同 p2w 机制）、"
                  "重叠软上限（沿用 p2w 的 shadow-overlap-atten.json，C_CAP=1.0/FOOT_R=0.55）、tint、z=1、水面裁影、灌木/碎石/芦苇平台暗斑全部不变。",
         "proposal": "σ/ss 为离线+引擎参数阶梯（.14/.10/.085/.06）比较后的探针取值，PROPOSED 待真人美术定版。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2x-m8-harness (copy of p2w-m8; regenerated 5+5 crown shadow textures + meta + params json; main.gd ROOT/prefix only)",
         "harness_snapshot": "harness/godot-harness-p2x-m8/",
         "layout_source": "同 p2r/p2t/p2u/p2v/p2w（未改）",
         "placed": 862, "texture_mem_bytes": 107306496,
         "draw_calls": {"map-fit": 1600, "out-2x": 416, "village": 113, "village-wide": 491, "field-upper": 106, "river-bank": 160},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.533, "village": 6.433, "village-wide": 6.500, "field-upper": 6.500, "river-bank": 6.700},
         "shadow_params": {"crown_silhouette_p2x": params,
                           "changed_vs_p2w": {"sigma_f": [0.14, 0.10], "smoothstep": [[0.22, 0.95], [0.24, 0.90]]},
                           "sigma_ladder_engine_notes": "σ .06/ss .35-.75：边缘发硬像剪纸、压过 demo 的柔和落影；σ .085/ss .30-.86：尚可略脆；σ .10/ss .24-.90：保软边且叶簇凹口可见，取此值（demo 孤立树落影为软圆斑、非清晰剪影）",
                           "texture_sizes": {sid: {"normal": meta[sid]["size"], "flip": meta[sid]["flip"]["size"]} for sid in meta},
                           "overlap_cap": {"table": "沿用 p2w shadow-overlap-atten.json（C_CAP=1.0, FOOT_R=0.55, casters=862）",
                                           "offline_coverage_p2x_textures": {"attenuated_max": 1.040, "attenuated_p99_9": 1.000, "attenuated_px_gt_1_0": 28, "attenuated_px_gt_1_5": 0,
                                                                              "unattenuated_max": 2.000, "unattenuated_px_gt_1_0": 7406, "unattenuated_px_gt_1_5": 1922,
                                                                              "note": "纹理变锐利后平台略高，衰减表沿用 p2w：max 1.040、>1.0 仅 28 px（p2w 贴图下为 1.000 / 0 px）"}},
                           "bush": [0.25, 0.08, 0.45, 0.55], "scree": [0.20, 0.06, 0.35, 0.45],
                           "width_factor": 1.20, "tint": [0.44, 0.49, 0.55], "plateau": 0.24, "tail_taper": 0.40, "tilt_deg": 18.4,
                           "water_clip": {"mask_channel": "water_mask.r", "smoothstep": [0.10, 0.35]}, "layer_z": 1},
         "luma_check_vs_p2w": luma_check,
         "open_items": "全部阴影参数为探针初值（PROPOSED）待真人美术定版；σ 与 smoothstep 的取舍偏主观（.10/.24-.90 为折中值）；"
                       "衰减表沿用 p2w（新贴图下离线覆盖 max 1.040、28 px 略超 1.0）；flip 只覆盖树类 5 模板；林团剪影仍无逐棵小树分瓣；水面裁影仅对 water_mask 生效。"}
json.dump(stats, open(os.path.join(OUT, "p2x-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
sids = list(meta.keys())
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-crown-params-p2x.json", "shadow-overlap-atten.json"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
print("luma village:", luma_check["village"])
print("luma village-wide:", luma_check["village-wide"])