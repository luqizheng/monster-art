# -*- coding: utf-8 -*-
"""p2x 树类阴影：树冠剪影投影「叶簇边缘细节」（PROPOSED）——修 p2w 遗留 OPEN：剪影为平滑蛋形、无叶簇凹凸。

p2v/p2w 的剪影投影用高斯模糊 σ=0.14×冠幅 + smoothstep(0.22,0.95)，模糊核比精灵上的叶簇（约 12–15 px）还大，
把叶团轮廓全抹平了，树影读作光滑椭圆蛋。本轮只改两个「软硬」参数（几何、剪切、压扁、对齐、尾淡、tint、z 全不变）：
  - σ 0.14 → 0.10×冠幅（约 6–7 px；先试过 0.06 与 0.085：0.06 边缘发硬、像剪纸，0.085 尚可；0.10 在保软边的前提下让叶簇凹口透出来，最接近 demo 的柔和落影）；
  - smoothstep(0.22, 0.95) → (0.24, 0.90)（与 σ 配套略收窄；试过 0.35/0.75 偏硬）。
每个树类模板照旧输出正常版 + flip 镜像版（投影前关于树干基部镜像、光向仍 +x），meta 结构同 p2w。

用法：python harness/m8_shadow_crown_p2x.py [sigma_f e0 e1]
"""
import json
import os
import sys
import numpy as np
from PIL import Image

DEST_DIR = r"D:\kudi-godot\map-pilot05-p2x-m8-harness\textures"
P2W_DIR = r"D:\kudi-godot\map-pilot05-p2w-m8-harness\textures"
SRC_DIR = os.path.join(DEST_DIR, "sprites")

# sid -> [文件名, anchor.x, anchor.y]（与 main.gd SPRITE_FILES 一致）
SPRITES = {
    "l3-tree-broadleaf-3q-b": ["l3-tree-broadleaf-3q-b-game-64px-warm.png", 1.7, -31.0],
    "l3-tree-broadleaf-3q-c": ["l3-tree-broadleaf-3q-c-game-68px-warm.png", -1.5, -31.0],
    "l3-tree-conifer-3q-a": ["l3-tree-conifer-3q-a-game-64px-warm.png", 0.8, -31.0],
    "l3-tree-conifer-3q-b": ["l3-tree-conifer-3q-b-game-60px-warm.png", 1.6, -28.5],
    "l3-forest-cluster-3q-c": ["l3-forest-cluster-3q-c-game-144px-warm.png", -0.5, -58.5],
}

SIGMA_F = 0.10
E0, E1 = 0.24, 0.90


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


def build(sid, fn, ax, ay, flip=False, kx=0.62, ky=0.21, sy=0.72, sigma_f=SIGMA_F,
          cx_f=0.34, cy_f=0.10, taper=0.40, e0=E0, e1=E1):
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
    # 对齐：投影包围盒中心 → 树干基部 + (cx_f, cy_f)·冠幅（与 p2v/p2w 同）
    tx = tx + (tbx + cx_f * crown - 0.5 * (float(tx[m].min()) + float(tx[m].max())))
    ty = ty + (tby + cy_f * crown - 0.5 * (float(ty[m].min()) + float(ty[m].max())))
    txi = tx.astype(np.int32); tyi = ty.astype(np.int32)
    pad = int(round(sigma_f * crown * 3)) + 2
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
    global SIGMA_F, E0, E1
    args = sys.argv[1:]
    if len(args) >= 3:
        SIGMA_F, E0, E1 = float(args[0]), float(args[1]), float(args[2])
    meta = {}
    for sid, (fn, ax, ay) in SPRITES.items():
        n = build(sid, fn, ax, ay, flip=False)
        f = build(sid, fn, ax, ay, flip=True)
        n["flip"] = f
        meta[sid] = n
        print(sid, "normal", n["size"], [round(v, 1) for v in n["origin"]],
              "| flip", f["size"], [round(v, 1) for v in f["origin"]])
    json.dump(meta, open(os.path.join(DEST_DIR, "shadow-crown-meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    # 参数留档（便于归档核对）
    json.dump({"sigma_f": SIGMA_F, "smoothstep": [E0, E1], "kx": 0.62, "ky": 0.21, "squash_y": 0.72,
               "cx_f": 0.34, "cy_f": 0.10, "taper": 0.40},
              open(os.path.join(DEST_DIR, "shadow-crown-params-p2x.json"), "w", encoding="utf-8"), indent=1)
    print("params sigma_f=%.3f smoothstep=(%.2f, %.2f)" % (SIGMA_F, E0, E1))


if __name__ == "__main__":
    main()