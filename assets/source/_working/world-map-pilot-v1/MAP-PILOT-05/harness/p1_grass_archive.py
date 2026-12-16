# -*- coding: utf-8 -*-
"""P1 草地修订：引擎截图归档 + 指标对照 + 总览拼图（CANDIDATE，不登记 manifest）。

输入（仓库外 harness 工程截图）：
  D:/kudi-godot/map-pilot05-p1-grass-harness/shots/p1-*.png   （M1b 公式 A/B：old M1 v2 vs P1 新草）
  D:/kudi-godot/map-pilot05-p1-m8-harness/shots/m8-*.png      （M8 整图：三地形 + 森林布局 + 放大树冠 + P1 草）
输出：validation/godot/p1-grass/
  p1-old-m1v2-t2048-z*.png / p1-p1-grass-t2048-z*.png / m8-p1-*.png
  p1-grass-shots-sheet.png / m8-p1-overview-sheet.png / m8-p1-maxzoom-sheet.png
  p1-grass-demo-vs-engine.png（demo 原生 1:1 vs 旧 vs 新，含 2x 局部）
  p1-grass-engine-metrics.json / p1-grass-godot-stats.json
指标口径与 M8 诊断一致：1:1 屏幕像素；demo 参考只作配色/比例对照（1942×1214，用户确认代表 max zoom-in）。
"""
import hashlib
import json
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # MAP-PILOT-05
P1_SHOTS = r"D:\kudi-godot\map-pilot05-p1-grass-harness\shots"
M8_SHOTS = r"D:\kudi-godot\map-pilot05-p1-m8-harness\shots"
REF = r"C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png"
OUT = os.path.join(ROOT, "validation", "godot", "p1-grass")
os.makedirs(OUT, exist_ok=True)


def gauss(img, r):
    rad = int(np.ceil(r * 3))
    x = np.arange(-rad, rad + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2.0 * r * r)); k /= k.sum()
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, img)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, out)
    return out.astype(np.float32)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def metrics(arr, crop=None):
    a = arr.astype(np.float32) / 255.0
    if crop:
        x0, y0, x1, y1 = crop
        a = a[y0:y1, x0:x1]
    l = luma(a)
    hp1 = l - gauss(l, 1.0); hp2 = l - gauss(l, 2.0); lp = gauss(l, 8.0)
    gx = np.abs(np.diff(l, axis=1)).mean(); gy = np.abs(np.diff(l, axis=0)).mean()
    m = a.reshape(-1, 3)
    mx = m.max(1); mn = m.min(1); d = mx - mn
    sat = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    r, g, b = m[:, 0], m[:, 1], m[:, 2]
    h = np.zeros_like(mx); nz = d > 1e-6
    rm = nz & (mx == r); gm = nz & (mx == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = ((g[rm] - b[rm]) / d[rm]) % 6
    h[gm] = (b[gm] - r[gm]) / d[gm] + 2
    h[bm] = (r[bm] - g[bm]) / d[bm] + 4
    return {"luma_mean": round(float(l.mean()), 4), "luma_sd": round(float(l.std()), 4),
            "HP_s1_sd": round(float(hp1.std()), 4), "HP_s2_sd": round(float(hp2.std()), 4),
            "LP_s8_sd": round(float(lp.std()), 4), "grad_ratio_gy_gx": round(float(gy / gx), 3),
            "H_mean": round(float(np.degrees(h[nz].mean() / 6.0 * 2 * np.pi)), 1),
            "S_mean": round(float(sat.mean()), 3), "V_mean": round(float(mx.mean()), 3)}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# 1) 复制截图
names_p1 = ["p1-old-m1v2-t2048-z0.5000.png", "p1-old-m1v2-t2048-z1.0000.png", "p1-old-m1v2-t2048-z2.0000.png",
            "p1-p1-grass-t2048-z0.5000.png", "p1-p1-grass-t2048-z1.0000.png", "p1-p1-grass-t2048-z2.0000.png"]
for n in names_p1:
    shutil.copy2(os.path.join(P1_SHOTS, n), os.path.join(OUT, n))
m8keys = ["map-fit", "out-2x", "maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]
for k in m8keys:
    shutil.copy2(os.path.join(M8_SHOTS, f"m8-{k}.png"), os.path.join(OUT, f"m8-p1-{k}.png"))

ref = np.asarray(Image.open(REF).convert("RGB"))
res = {}
for i, c in enumerate([(600, 520, 900, 700), (1560, 260, 1840, 440), (1760, 620, 1920, 780)]):
    res[f"demo_ref_crop{i}"] = metrics(ref, c)
res["engine_old_m1v2_z1"] = metrics(np.asarray(Image.open(os.path.join(OUT, "p1-old-m1v2-t2048-z1.0000.png")).convert("RGB")))
res["engine_p1_z1"] = metrics(np.asarray(Image.open(os.path.join(OUT, "p1-p1-grass-t2048-z1.0000.png")).convert("RGB")))
res["engine_p1_z0.5"] = metrics(np.asarray(Image.open(os.path.join(OUT, "p1-p1-grass-t2048-z0.5000.png")).convert("RGB")))
res["m8_p1_grass_only"] = metrics(np.asarray(Image.open(os.path.join(OUT, "m8-p1-maxzoom-grass.png")).convert("RGB")), (20, 60, 360, 360))
res["m8_old_grass_only"] = metrics(np.asarray(Image.open(os.path.join(ROOT, "validation", "godot", "m8-forest", "m8-maxzoom-grass.png")).convert("RGB")), (20, 60, 360, 360))
json.dump({"schema": "p1-grass-engine-metrics-v1", "status": "CANDIDATE",
           "basis": "1:1 native screen px, zoom 1.0 = game max zoom-in; demo crop coords in 1942x1214 ref",
           "metrics": res}, open(os.path.join(OUT, "p1-grass-engine-metrics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 2) demo vs old vs new 对比图
W, H = 384, 256
refi = Image.open(REF).convert("RGB")
old = Image.open(os.path.join(OUT, "p1-old-m1v2-t2048-z1.0000.png")).convert("RGB")
new = Image.open(os.path.join(OUT, "p1-p1-grass-t2048-z1.0000.png")).convert("RGB")
cols = [("DEMO ref A (1:1)", refi.crop((960, 300, 960 + W, 300 + H))),
        ("DEMO ref B (1:1)", refi.crop((1240, 250, 1240 + W, 250 + H))),
        ("OLD M1 v2 (engine z1)", old.crop((320, 160, 320 + W, 160 + H))),
        ("P1 NEW (engine z1)", new.crop((320, 160, 320 + W, 160 + H)))]
sheet = Image.new("RGB", (W * 4 + 50, H + 32 + 340), (24, 24, 24))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(cols):
    x = 10 + i * (W + 10)
    d.text((x, 8), label, fill=(240, 240, 240)); sheet.paste(im, (x, 28))
    sheet.paste(im.crop((110, 60, 270, 220)).resize((320, 320), Image.LANCZOS), (x + 32, H + 44))
sheet.save(os.path.join(OUT, "p1-grass-demo-vs-engine.png"))

# 3) 总览拼图
def grid(files, labels, cols_n, cols, cell, out_name, title):
    cw, ch = cell
    rows_n = (len(files) + cols_n - 1) // cols_n
    sh = Image.new("RGB", (cols_n * (cw + 8) + 8, 28 + rows_n * (ch + 26) + 8), (24, 24, 24))
    dd = ImageDraw.Draw(sh); dd.text((10, 6), title, fill=(240, 240, 240))
    for i, (f, lb) in enumerate(zip(files, labels)):
        im = Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS)
        x = 8 + (i % cols_n) * (cw + 8); y = 28 + (i // cols_n) * (ch + 26)
        dd.text((x, y), lb, fill=(220, 220, 220)); sh.paste(im, (x, y + 14))
    sh.save(os.path.join(OUT, out_name))

grid([os.path.join(OUT, n) for n in names_p1],
     ["OLD M1 v2  z0.5", "OLD M1 v2  z1.0 (max zoom-in)", "OLD M1 v2  z2.0",
      "P1 NEW  z0.5", "P1 NEW  z1.0 (max zoom-in)", "P1 NEW  z2.0"],
     3, 4, (512, 288), "p1-grass-shots-sheet.png", "P1 grass rebuild — M1b formula A/B (Godot 4.7.2 Forward+, 1024x576, 1:1 crop scaled 0.5)")
grid([os.path.join(OUT, f"m8-p1-{k}.png") for k in ["map-fit", "out-2x"]],
     ["map-fit zoom 0.25", "out-2x zoom 0.50"], 1, 4, (1024, 576), "m8-p1-overview-sheet.png",
     "M8 + P1 grass + enlarged crowns (60-68 px) — overview")
grid([os.path.join(OUT, f"m8-p1-{k}.png") for k in ["maxzoom-grass", "maxzoom-soil-boundary", "maxzoom-rock-boundary"]],
     ["max zoom-in: grass + forest", "max zoom-in: soil boundary", "max zoom-in: rock boundary"], 1, 4, (1024, 576),
     "m8-p1-maxzoom-sheet.png", "M8 + P1 grass + enlarged crowns — max zoom-in (zoom 1.0 = game max zoom-in)")

# 4) 引擎性能/哈希记录（来自 harness 日志）
stats = {"schema": "p1-grass-godot-stats-v1", "status": "CANDIDATE",
         "godot": "4.7.2-stable (official) mono win64", "renderer": "NVIDIA GeForce RTX 4060 Laptop GPU (Vulkan, Forward Plus)",
         "viewport": "1024x576", "zoom_basis": "zoom 1.0 = game max zoom-in (1 world px = 1 screen px)",
         "p1_grass_harness": {"draw_calls": 1, "texture_mem_bytes": 44007424,
                              "avg_frame_ms": {"old-z0.5": 8.067, "old-z1.0": 6.767, "old-z2.0": 6.633,
                                               "p1-z0.5": 6.733, "p1-z1.0": 6.667, "p1-z2.0": 6.733}},
         "p1_m8_harness": {"placed": 770, "texture_mem_bytes": 67706368,
                           "draw_calls": {"map-fit": 660, "out-2x": 177, "maxzoom-grass": 68,
                                          "maxzoom-soil-boundary": 47, "maxzoom-rock-boundary": 25},
                           "avg_frame_ms": {"map-fit": 8.067, "out-2x": 6.733, "maxzoom-grass": 6.7,
                                            "maxzoom-soil-boundary": 6.767, "maxzoom-rock-boundary": 6.6}},
         "textures": {}}
for rel in ["M1-SOURCE-LIB/validation/grass-p1-detail-2048-candidate.png",
            "M1-SOURCE-LIB/validation/grass-p1-base-lowfreq-2048x1152-candidate.png"]:
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    stats["textures"][os.path.basename(p)] = {"size": list(im.size), "bytes": os.path.getsize(p), "sha256": sha(p)}
json.dump(stats, open(os.path.join(OUT, "p1-grass-godot-stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=1))
print("archived to", OUT)