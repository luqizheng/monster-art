# -*- coding: utf-8 -*-
"""p2w 阴影口径探针第四轮（CANDIDATE / PROPOSED）：修 p2v 两项遗留 OPEN——flip 镜像 + 密林重叠软上限。

- 树类剪影阴影 flip 镜像：树类模板新增手性镜像贴图 `shadow-crown-<sid>-flip.png`（在投影前把精灵剪影关于树干基部竖轴
  镜像，光向仍 +x；参数同 p2v，正常版与 p2v 贴图逐字节一致），`main.gd` 在精灵 flip=true 时改用镜像版（309/862 个）。
- 密林重叠「软上限」：按邻域密度逐阴影精灵给 strength 乘衰减 f_i = 1/(1 + D_i/C_CAP)（`harness/m8_shadow_overlap.py`
  预算 → `shadow-overlap-atten.json`，与 forest-layout sprites 同序；C_CAP=1.0、FOOT_R=0.55、casters=862）。
- 其余与 p2v 相同：布局/精灵/地形/乘色 tint/z=1/水面裁影/灌木碎石芦苇平台暗斑。

归档：截图、总览/近景拼图、p2v/p2w 对照、flip 离线对照、统计与 harness 快照入库。
"""
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2w-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2v-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2w-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2w-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2w-{k}.png"), os.path.join(OUT, f"m8-p2w-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2w-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2w-overview-sheet.png",
      "p2w shadow (p2v crown-silhouette + flip-mirrored silhouettes + overlap soft cap C=1.0) — overview")
stack([os.path.join(OUT, f"m8-p2w-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2w-maxzoom-sheet.png", "p2w shadow — max zoom-in")


def luma(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


# ---- 三栏对照：p2v / p2w / demo（village-wide 密林带裁剪） ----
BOX_VW = (784, 172, 1010, 372)
aV = Image.open(os.path.join(OLD, "m8-p2v-village-wide.png")).convert("RGB").crop(BOX_VW)
bV = Image.open(os.path.join(OUT, "m8-p2w-village-wide.png")).convert("RGB").crop(BOX_VW)
SC = 2
aV = aV.resize((aV.width * SC, aV.height * SC), Image.LANCZOS)
bV = bV.resize((bV.width * SC, bV.height * SC), Image.LANCZOS)
panels = [("p2v 上一轮（剪影投影，无 flip 镜像 / 无重叠上限）", aV), ("p2w 本轮（+flip 镜像 + 重叠软上限 C=1.0）", bV)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((990, 300, 1160, 470)).resize((aV.height, aV.height), Image.LANCZOS)
    panels.append(("demo 参考（孤立树）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
H = max(p[1].height for p in panels) + 40
sheet = Image.new("RGB", (W, H), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2w-vs-p2v-shadow-compare.png"))

# ---- 重叠软上限 2×2 前后对照（village-wide / village） ----
BOX_V = (700, 330, 940, 560)
rows = [("village-wide", BOX_VW), ("village", BOX_V)]
cw, ch = 452, 400
grid = Image.new("RGB", (10 + (cw + 10) * 2, 56 + (ch + 30) * 2), (24, 24, 24))
dd = ImageDraw.Draw(grid)
dd.text((10, 6), "p2v (before)", fill=(240, 240, 240), font=FONT); dd.text((10 + cw + 10, 6), "p2w (after, C=1.0)", fill=(240, 240, 240), font=FONT)
for r, (k, box) in enumerate(rows):
    ia = Image.open(os.path.join(OLD, f"m8-p2v-{k}.png")).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS)
    ib = Image.open(os.path.join(OUT, f"m8-p2w-{k}.png")).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS)
    yy = 56 + r * (ch + 30)
    dd.text((10, yy - 16), k, fill=(220, 220, 220), font=FONT)
    grid.paste(ia, (10, yy)); grid.paste(ib, (10 + cw + 10, yy))
grid.save(os.path.join(OUT, "p2w-overlap-before-after.png"))

# ---- flip 镜像离线对照（5 模板：正常版 | 镜像版 | 差异×3，alpha 可视化，2× 放大，十字=树干基部） ----
meta = json.load(open(os.path.join(SRC, "textures", "shadow-crown-meta.json"), encoding="utf-8"))
sids = list(meta.keys())
cell_w, cell_h = 288, 184
UP = 2
fl = Image.new("RGB", (10 + (cell_w + 10) * 3, 34 + (cell_h + 24) * len(sids)), (24, 24, 24))
dd = ImageDraw.Draw(fl)
for j, t in enumerate(["normal", "flip (mirrored about trunk base)", "|normal - flip| x3"]):
    dd.text((10 + j * (cell_w + 10), 6), t, fill=(240, 240, 240), font=FONT)
iou = {}
for i, sid in enumerate(sids):
    m = meta[sid]
    yy = 34 + i * (cell_h + 24)
    dd.text((10, yy - 16), sid.split("-", 1)[1], fill=(220, 220, 220), font=FONT)
    canv = []
    for j, ent in enumerate([m, m["flip"]]):
        a = np.asarray(Image.open(os.path.join(SRC, "textures", ent["file"])))[..., 3].astype(np.float32) / 255.0
        h, w = a.shape
        up = 2 if (w * 2 <= cell_w - 8 and h * 2 <= cell_h - 8) else 1
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w * up, h * up), Image.BILINEAR)).astype(np.float32) / 255.0
        c = np.zeros((cell_h, cell_w), np.float32)
        ox, oy = ent["origin"]
        x0 = int(round(cell_w / 2 - ox * up)); y0 = int(round(cell_h / 2 - 10 - oy * up))
        hh, ww = a.shape
        xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(cell_w, x0 + ww), min(cell_h, y0 + hh)
        c[ys0:ys1, xs0:xs1] = a[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
        canv.append(c)
    cn, cf = canv
    iou[sid] = round(float(np.minimum(cn, cf).sum() / np.maximum(cn, cf).sum()), 3)
    ims = []
    for c in (cn, cf):
        g = (40 + c * 215).astype(np.uint8)
        im = Image.fromarray(np.stack([g, g, g], -1)); d2 = ImageDraw.Draw(im)
        d2.line([(cell_w // 2, 0), (cell_w // 2, cell_h)], fill=(200, 80, 80), width=1)
        d2.line([(0, cell_h // 2 - 10), (cell_w, cell_h // 2 - 10)], fill=(200, 80, 80), width=1)
        ims.append(im)
    dg = np.clip(np.abs(cn - cf) * 3.0, 0, 1)
    ims.append(Image.fromarray(np.stack([(dg * 255).astype(np.uint8), (dg * 160).astype(np.uint8), np.zeros_like(dg, dtype=np.uint8)], -1)))
    for j, im in enumerate(ims):
        fl.paste(im, (10 + j * (cell_w + 10), yy))
fl.save(os.path.join(OUT, "p2w-crown-flip-offline.png"))

# ---- 实测数字 ----
luma_check = {}
for k in KEYS:
    la = luma(os.path.join(OLD, f"m8-p2v-{k}.png")); lb = luma(os.path.join(OUT, f"m8-p2w-{k}.png"))
    d = lb - la
    luma_check[k] = {"p2v_min": round(float(la.min()), 3), "p2w_min": round(float(lb.min()), 3),
                     "p2v_p1": round(float(np.percentile(la, 1)), 3), "p2w_p1": round(float(np.percentile(lb, 1)), 3),
                     "diff_mean": round(float(d.mean()), 4), "diff_max_brighter": round(float(d.max()), 3),
                     "diff_max_darker": round(float(d.min()), 3),
                     "px_brighter_gt_0.03": int((d > 0.03).sum()), "px_darker_gt_0.03": int((d < -0.03).sum()),
                     "px_brighter_gt_0.10": int((d > 0.10).sum())}

layout = json.load(open(os.path.join(SRC, "forest-layout.json"), encoding="utf-8"))["sprites"]
atten = json.load(open(os.path.join(SRC, "textures", "shadow-overlap-atten.json"), encoding="utf-8"))
tree_ids = set(meta.keys())
n_flip_tree = sum(1 for p in layout if p["flip"] and p["id"] in tree_ids)
f = atten["factors"]

stats = {"schema": "p2w-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "阴影口径探针 p2w：在 p2v（树类树冠剪影投影 + 水面裁影）基础上修两项 OPEN——(1) 树类 flip 镜像："
                  "新增 -flip.png 手性镜像剪影贴图（投影前关于树干基部竖轴镜像剪影，光向仍 +x），flip=true 的树类精灵改用镜像版（"
                  + str(n_flip_tree) + "/862）；(2) 密林重叠软上限：逐阴影精灵 strength 乘 f_i=1/(1+D_i/C_CAP)（C_CAP=1.0，FOOT_R=0.55，"
                  "casters=862；离线 harness/m8_shadow_overlap.py → shadow-overlap-atten.json）。其余同 p2v（布局/精灵/地形/tint/z=1/水面裁影/灌木碎石芦苇平台暗斑）。",
         "proposal": "全部参数为探针初值（PROPOSED）待真人美术定版。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2w-m8-harness (copy of p2v-m8; + 5 flip shadow textures + shadow-overlap-atten.json; main.gd selects flip texture & scales strength)",
         "harness_snapshot": "harness/godot-harness-p2w-m8/",
         "layout_source": "同 p2r/p2t/p2u/p2v（未改）",
         "placed": 862, "texture_mem_bytes": 107494912,
         "draw_calls": {"map-fit": 1600, "out-2x": 418, "village": 114, "village-wide": 491, "field-upper": 107, "river-bank": 161},
         "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.733, "village": 6.500, "village-wide": 6.667, "field-upper": 6.600, "river-bank": 6.733},
         "shadow_params": {"crown_silhouette": {"kx": 0.62, "ky": 0.21, "squash_y": 0.72, "sigma_f": 0.14, "cx_f": 0.34, "cy_f": 0.10, "taper": 0.40, "smoothstep": [0.22, 0.95],
                                                "flip_mirror": {"enabled": True, "mirror_axis": "trunk-base vertical axis (pre-projection)", "light_dir_kept": "+x", "templates": 5, "normal_identical_to_p2v": True, "silhouette_iou_normal_vs_flip": iou}},
                           "overlap_cap": {"enabled": True, "C_CAP": 1.0, "FOOT_R": 0.55,
                                           "formula": "f_i = 1/(1+D_i/C_CAP); D_i = sum_j strength_j*clamp(1-d_ij/(R_i+R_j),0,1); R=FOOT_R*crown*scale",
                                           "casters": len(layout),
                                           "factor_stats": {"min": round(float(min(f)), 3), "median": round(float(np.median(f)), 3),
                                                            "isolated_gt_0.95": int(sum(1 for v in f if v > 0.95)), "lt_0.75": int(sum(1 for v in f if v < 0.75)), "lt_0.5": int(sum(1 for v in f if v < 0.5))},
                                           "offline_coverage": {"unattenuated": {"max": 1.984, "p99.9": 1.796, "p99": 1.298, "px_gt_1.0": 8215, "px_gt_1.5": 1485},
                                                                "attenuated_C1.0": {"max": 1.000, "p99.9": 0.996, "p99": 0.953, "px_gt_1.0": 0, "px_gt_1.5": 0},
                                                                "note": "半分辨率 2048×1152 离线合成树类剪影 alpha 之和（不含灌木/碎石/芦苇）；attenuated 列由 harness/m8_shadow_overlap.py 1.00 打印"}},
                           "bush": [0.25, 0.08, 0.45, 0.55], "scree": [0.20, 0.06, 0.35, 0.45],
                           "width_factor": 1.20, "tint": [0.44, 0.49, 0.55], "plateau": 0.24, "tail_taper": 0.40, "tilt_deg": 18.4,
                           "water_clip": {"mask_channel": "water_mask.r", "smoothstep": [0.10, 0.35]}, "layer_z": 1},
         "luma_check_vs_p2v": luma_check,
         "open_items": "全部阴影参数为探针初值（PROPOSED）待真人美术定版；重叠上限为离线邻域密度近似（非屏幕空间精确合成，极端布局下局部覆盖可略偏离 1.0）；"
                       "flip 镜像贴图只覆盖树类 5 模板（灌木/碎石/芦苇为对称平台暗斑，不区分手性）；林团剪影仍为平滑轮廓未做细叶形；水面裁影仅对 water_mask 生效。"}
json.dump(stats, open(os.path.join(OUT, "p2w-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader", "forest-layout.json"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json", "shadow-overlap-atten.json"] + \
          [f"shadow-crown-{sid}.png" for sid in sids] + [meta[sid]["flip"]["file"] for sid in sids]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))
print("iou", iou, "flip_tree", n_flip_tree, "factor_stats", stats["shadow_params"]["overlap_cap"]["factor_stats"])