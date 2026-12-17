# -*- coding: utf-8 -*-
"""p2v 阴影口径探针第三轮（CANDIDATE / PROPOSED）：树类由椭圆暗斑升级为「树冠剪影投影」阴影。

- 树类（阔叶 3q-b/c、针叶 3q-a/b、林团 3q-c）：用精灵 alpha 剪影做投影变形（沿光向剪切 + 竖向压扁 0.72），
  高斯模糊（σ=0.14 冠幅）→ smoothstep(0.22, 0.95) 平台化 → 沿光向尾淡 40%；
  贴图按画布像素 1:1 生成、meta 记录树干基部在贴图内的位置（`harness/m8_shadow_crown.py`）。
- 灌木/碎石/芦苇：沿用 p2u 平台暗斑（shadow-blob-taper.png）。
- 着色器新增「水面裁影」：按 water_mask.r 在 0.10–0.35 软过渡乘掉阴影，树影不再压到水面。
- 布局/精灵/地形不变（862 节点）。

归档：截图、总览/近景拼图、三栏对照（p2u / p2v / demo）、统计与 harness 快照入库。
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
SRC = r"D:\kudi-godot\map-pilot05-p2v-m8-harness"
NEW = os.path.join(SRC, "shots")
OLD = os.path.join(ROOT, "validation", "godot", "p2u-m8")
OUT = os.path.join(ROOT, "validation", "godot", "p2v-m8")
SNAP = os.path.join(ROOT, "harness", "godot-harness-p2v-m8")
os.makedirs(OUT, exist_ok=True)

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
for k in KEYS:
    shutil.copy2(os.path.join(NEW, f"m8-p2v-{k}.png"), os.path.join(OUT, f"m8-p2v-{k}.png"))


def stack(files, labels, out_name, title, w=1024, h=576):
    sh = Image.new("RGB", (w + 16, 28 + len(files) * (h + 24) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240), font=FONT)
    for i, (f, lb) in enumerate(zip(files, labels)):
        yy = 28 + i * (h + 24)
        dd.text((10, yy), lb, fill=(220, 220, 220), font=FONT); sh.paste(Image.open(f).convert("RGB"), (8, yy + 14))
    sh.save(os.path.join(OUT, out_name))


stack([os.path.join(OUT, f"m8-p2v-{k}.png") for k in ["map-fit", "out-2x"]],
      ["map-fit zoom 0.25", "out-2x zoom 0.50"], "m8-p2v-overview-sheet.png", "p2v shadow (crown-silhouette projected for trees + p2u blob for bush/scree, water-clipped) — overview")
stack([os.path.join(OUT, f"m8-p2v-{k}.png") for k in ["river-bank", "village", "field-upper"]],
      ["max zoom-in: river bank", "max zoom-in: village", "max zoom-in: fields"],
      "m8-p2v-maxzoom-sheet.png", "p2v shadow — max zoom-in")

RECT = (640, 320, 900, 520)
aW = Image.open(os.path.join(OLD, "m8-p2u-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
bW = Image.open(os.path.join(OUT, "m8-p2v-field-upper.png")).convert("RGB").crop(RECT).resize((780, 600), Image.LANCZOS)
panels = [("p2u 上一轮（椭圆平台暗斑 + 倾斜）", aW), ("p2v 本轮（树冠剪影投影 + 水面裁影）", bW)]
demo_src = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
if os.path.exists(demo_src):
    d = Image.open(demo_src).convert("RGB").crop((990, 300, 1160, 470)).resize((600, 600), Image.LANCZOS)
    panels.append(("demo 参考（孤立树）", d))
W = sum(p[1].width for p in panels) + 10 * (len(panels) + 1)
sheet = Image.new("RGB", (W, 650), (24, 24, 24))
dd = ImageDraw.Draw(sheet); x = 10
for label, im in panels:
    dd.text((x + 4, 6), label, fill=(240, 240, 240), font=FONT)
    sheet.paste(im, (x, 34)); x += im.width + 10
sheet.save(os.path.join(OUT, "p2v-vs-p2u-shadow-compare.png"))

stats = {"schema": "p2v-m8-godot-stats-v1", "status": "CANDIDATE",
         "scope": "Shadow口径探针 p2v：树类（阔叶3q-b/c、针叶3q-a/b、林团3q-c）阴影由椭圆暗斑改为「树冠剪影投影」——精灵 alpha 剪影沿光向剪切(kx=0.62,ky=0.21) + 竖向压扁 0.72 → 高斯模糊 σ=0.14×冠幅 → smoothstep(0.22,0.95) 平台化 → 沿 +x 尾淡 40%；投影包围盒中心对齐树干+(0.34,0.10)×冠幅。灌木/碎石/芦苇沿用 p2u 平台暗斑（强度 0.45/0.35）。shadow.gdshader 增水面裁影（water_mask.r 0.10–0.35 软过渡）。布局/精灵/地形不变（862 节点）。",
         "proposal": "树类阴影贴图为逐模板预生成（harness/m8_shadow_crown.py → shadow-crown-<sid>.png + shadow-crown-meta.json，按画布像素 1:1 使用，scale=s，不做旋转/翻转）；乘色 tint=(0.44,0.49,0.55)、blend_mul、独立阴影层 z=1 与 p2t/p2u 相同。",
         "godot": "4.7.2-stable (official) mono win64",
         "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "harness": "D:/kudi-godot/map-pilot05-p2v-m8-harness (copy of p2u-m8; crown shadow textures + meta + water-clip shader)",
         "harness_snapshot": "harness/godot-harness-p2v-m8/",
         "layout_source": "同 p2r/p2t/p2u（M8-FOREST/validation/forest-layout-p2r.json）",
         "placed": 862, "texture_mem_bytes": 106776576,
         "draw_calls": {"map-fit": 1600, "out-2x": 418, "village": 114, "village-wide": 491, "field-upper": 107, "river-bank": 161},
         "avg_frame_ms": {"map-fit": 7.867, "out-2x": 6.700, "village": 6.767, "village-wide": 6.667, "field-upper": 6.900, "river-bank": 6.767},
         "shadow_params": {"tree_silhouette": {"kx": 0.62, "ky": 0.21, "squash_y": 0.72, "sigma_f": 0.14, "cx_f": 0.34, "cy_f": 0.10, "taper": 0.40, "smoothstep": [0.22, 0.95]},
                           "bush": [0.25, 0.08, 0.45, 0.55], "scree": [0.20, 0.06, 0.35, 0.45],
                           "width_factor": 1.20, "tint": [0.44, 0.49, 0.55], "plateau": 0.24, "tail_taper": 0.40, "tilt_deg": 18.4,
                           "water_clip": {"mask_channel": "water_mask.r", "smoothstep": [0.10, 0.35]}, "layer_z": 1},
         "crown_shadow_bbox_crown_units": {"broadleaf-3q-b": [-0.16, 0.82, -0.21, 0.35], "broadleaf-3q-c": [-0.19, 0.81, -0.19, 0.36],
                                            "conifer-3q-a": [-0.16, 0.86, -0.20, 0.44], "conifer-3q-b": [-0.16, 0.84, -0.19, 0.47],
                                            "forest-cluster-3q-c": [-0.15, 0.85, -0.17, 0.35]},
         "luma_check": {"p2v_field_upper_min_luma": 0.114, "p2u_field_upper_min_luma": 0.108,
                        "p2v_p0.5pct": 0.163, "p2u_p0.5pct": 0.159,
                        "water_clip_check": "river-bank 视图水面像素(p2v 与 p2u 比)：水上无任何像素变暗>0.02；3902 px 变亮>0.02（原 p2u 阴影溢到水面的部分被裁掉）"},
         "open_items": "阴影参数为探针初值（PROPOSED）待真人美术定版；树类阴影不做翻转（flip 时剪影不镜像）；密林重叠乘色压暗上限未设；林团（3q-c）与单独树共用剪影法，叶簇凹凸为平滑轮廓、未做细节叶形；水面裁影仅对 water_mask 生效，路/田上仍正常落影。"}
json.dump(stats, open(os.path.join(OUT, "p2v-m8-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

os.makedirs(SNAP, exist_ok=True)
for fn in ["project.godot", "main.tscn", "main.gd", "stitch.gdshader", "shadow.gdshader"]:
    shutil.copy2(os.path.join(SRC, fn), os.path.join(SNAP, fn))
shutil.copy2(os.path.join(SRC, "forest-layout.json"), os.path.join(SNAP, "forest-layout.json"))
for fn in ["shadow-blob-taper.png", "shadow-crown-meta.json",
           "shadow-crown-l3-tree-broadleaf-3q-b.png", "shadow-crown-l3-tree-broadleaf-3q-c.png",
           "shadow-crown-l3-tree-conifer-3q-a.png", "shadow-crown-l3-tree-conifer-3q-b.png",
           "shadow-crown-l3-forest-cluster-3q-c.png"]:
    shutil.copy2(os.path.join(SRC, "textures", fn), os.path.join(SNAP, fn))

print("archived", sorted(os.listdir(OUT)))