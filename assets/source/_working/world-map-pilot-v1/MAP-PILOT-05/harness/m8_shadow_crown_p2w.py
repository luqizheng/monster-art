# -*- coding: utf-8 -*-
"""p2w 树类阴影：树冠剪影投影「镜像版」贴图（PROPOSED）——修复 p2v 遗留的 flip 不镜像。

p2v 里约一半树/林团精灵 flip_h=true（阔叶 3q-b 97/173、3q-c 100/175、针叶 3q-a 46/97、3q-b 41/79、林团 25/44），
但阴影贴图只有「未翻转」一份，镜像树的树冠剪影与影子轮廓对不上。
做法：对每个树类模板生成两份贴图——
  - 正常版：与 p2v 完全一致（同参数、同字节；脚本会与 p2v harness 中现有文件逐字节比对，不一致即报错并中止）。
  - 镜像版（`shadow-crown-<sid>-flip.png`）：在投影之前先把精灵 alpha 剪影关于树干基部竖轴镜像（xs → 2·tbx − xs），
    再走与正常版相同的剪切/压扁（光向仍为全局 +x，不随翻转改变）、模糊、平台化、沿 +x 尾淡。
meta 每个 sid 增加 "flip": {"file", "size", "origin"}；"origin" 为树干基部在贴图内的像素坐标。

用法：python harness/m8_shadow_crown_p2w.py
"""
import json
import os
import numpy as np
from PIL import Image

DEST_DIR = r"D:\kudi-godot\map-pilot05-p2w-m8-harness\textures"
P2V_DIR = r"D:\kudi-godot\map-pilot05-p2v-m8-harness\textures"
SRC_DIR = os.path.join(DEST_DIR, "sprites")

# sid -> [文件名, anchor.x, anchor.y]（与 main.gd SPRITE_FILES 一致）
SPRITES = {
    "l3-tree-broadleaf-3q-b": ["l3-tree-broadleaf-3q-b-game-64px-warm.png", 1.7, -31.0],
    "l3-tree-broadleaf-3q-c": ["l3-tree-broadleaf-3q-c-game-68px-warm.png", -1.5, -31.0],
    "l3-tree-conifer-3q-a": ["l3-tree-conifer-3q-a-game-64px-warm.png", 0.8, -31.0],
    "l3-tree-conifer-3q-b": ["l3-tree-conifer-3q-b-game-60px-warm.png", 1.6, -28.5],
    "l3-forest-cluster-3q-c": ["l3-forest-cluster-3q-c-game-144px-warm.png", -0.5, -58.5],
}


def gauss_blur(a, sigma):
    r = max(1, int(round(sigma * 3)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2 * sigma * sigma)); k /= k.sum()
    p = np.pad(a, ((0, 0), (r, r)), mode="constant")
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * p[:, i:i + a.shape[1]]
    p = np.pad(out, ((r, r), (0, 0)), mode="constant")
    out2 = np.zeros_like(a)
    for i, w in enumerate(k):
        out2 += w * p[i:i + a.shape[0], :]
    return out2


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def build(sid, fn, ax, ay, flip=False, kx=0.62, ky=0.21, sy=0.72, sigma_f=0.14,
          cx_f=0.34, cy_f=0.10, taper=0.40, e0=0.22, e1=0.95):
    img = Image.open(os.path.join(SRC_DIR, fn)).convert("RGBA")
    a = np.asarray(img).astype(np.float32)[..., 3] / 255.0
    H, W = a.shape
    tbx, tby = W / 2.0 - ax, H / 2.0 - ay
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    if flip:
        # 镜像剪影：关于树干基部竖轴 x = tbx 水平翻转（光向 +x 不变）
        xs = 2.0 * tbx - xs
    m = a > 0.35
    crown = float(xs[m].max() - xs[m].min())
    h = np.clip(tby - ys, 0.0, None)
    tx = np.round(xs + kx * h).astype(np.float32)
    ty = np.round(tby + (ys - tby) * sy + ky * h).astype(np.float32)
    # 对齐：投影包围盒中心 → 树干基部 + (cx_f, cy_f)·冠幅
    tx = tx + (tbx + cx_f * crown - 0.5 * (float(tx[m].min()) + float(tx[m].max())))
    ty = ty + (tby + cy_f * crown - 0.5 * (float(ty[m].min()) + float(ty[m].max())))
    txi = tx.astype(np.int32); tyi = ty.astype(np.int32)
    pad = int(round(sigma_f * crown * 3))
    minx, maxx = int(txi[m].min()) - pad, int(txi[m].max()) + pad
    miny, maxy = int(tyi[m].min()) - pad, int(tyi[m].max()) + pad
    TW, TH = maxx - minx + 1, maxy - miny + 1
    acc = np.zeros((TH, TW), dtype=np.float32)
    np.add.at(acc, (tyi[m] - miny, txi[m] - minx), 1.0)
    bl = gauss_blur(acc, sigma_f * crown)
    v = bl / max(float(bl.max()), 1e-6)
    alpha = smoothstep(e0, e1, v)
    gy, gx = np.mgrid[0:TH, 0:TW].astype(np.float32)
    gx += minx; gy += miny
    d = (gx - tbx) / (0.95 * crown)
    alpha *= 1.0 - taper * np.clip((d - 0.30) / 0.70, 0.0, 1.0)
    alpha = np.clip(alpha, 0.0, 1.0)
    out = np.zeros((TH, TW, 4), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (alpha * 255.0).astype(np.uint8)
    name = f"shadow-crown-{sid}-flip.png" if flip else f"shadow-crown-{sid}.png"
    Image.fromarray(out, "RGBA").save(os.path.join(DEST_DIR, name))
    return {"file": name, "size": [TW, TH],
            "origin": [float(tbx - minx), float(tby - miny)], "crown": crown}


def main():
    meta = {}
    same = 0
    for sid, (fn, ax, ay) in SPRITES.items():
        n = build(sid, fn, ax, ay, flip=False)
        f = build(sid, fn, ax, ay, flip=True)
        # 正常版必须与 p2v 现有贴图逐字节一致
        b_new = open(os.path.join(DEST_DIR, n["file"]), "rb").read()
        b_old = open(os.path.join(P2V_DIR, n["file"]), "rb").read()
        assert b_new == b_old, f"normal variant differs from p2v: {sid}"
        same += 1
        n["flip"] = f
        meta[sid] = n
        print(sid, "normal", n["size"], [round(v, 1) for v in n["origin"]],
              "| flip", f["size"], [round(v, 1) for v in f["origin"]], "| normal==p2v ok")
    json.dump(meta, open(os.path.join(DEST_DIR, "shadow-crown-meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("templates:", len(meta), "normal identical to p2v:", same)


if __name__ == "__main__":
    main()