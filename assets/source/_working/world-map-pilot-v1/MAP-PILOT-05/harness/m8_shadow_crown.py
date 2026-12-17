# -*- coding: utf-8 -*-
"""p2v 树类阴影：树冠剪影投影（PROPOSED）——替换 p2u 的椭圆暗斑，给乔木/林团「随冠形」的阴影轮廓。

流程（每个树类模板）：
1. 取精灵 alpha（阈值 0.35）作为冠形剪影；树干基部在画布坐标 = (W/2 - anchor.x, H/2 - anchor.y)。
2. 投影变换：x' = x + kx·h（h = 树干基部以上的高度），y' = tby + sy·(y − tby) + ky·h —— 树越高落得越靠右下，
   同时按 sy 竖向压扁（3/4 视角下地面影的压扁量）。
3. 整体平移，使投影后包围盒中心落在 树干 +(cx_f, cy_f)·冠幅（对齐到 p2t/p2u 的口径）。
4. 累加 → 高斯模糊 σ = sigma_f·冠幅 → 归一 → smoothstep(e0, e1) 平台化（内部满强度、边缘软）。
5. 沿 +x（光向远端）从 0.30 冠幅到 0.95 冠幅再降 taper（根深尾淡）。
6. 输出 RGBA（RGB 全白、alpha=强度）与 meta（每模板贴图尺寸、树干基部在贴图内的像素坐标）。
颜色/乘色混合仍由 shadow.gdshader（blend_mul, tint 0.44/0.49/0.55）负责；灌木/碎石/芦苇仍走 p2u 平斑。
"""
import json
import os
import numpy as np
from PIL import Image

DEST_DIR = r"D:\kudi-godot\map-pilot05-p2v-m8-harness\textures"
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


def build(sid, fn, ax, ay, kx=0.62, ky=0.21, sy=0.72, sigma_f=0.14,
          cx_f=0.34, cy_f=0.10, taper=0.40, e0=0.22, e1=0.95):
    img = Image.open(os.path.join(SRC_DIR, fn)).convert("RGBA")
    a = np.asarray(img).astype(np.float32)[..., 3] / 255.0
    H, W = a.shape
    tbx, tby = W / 2.0 - ax, H / 2.0 - ay
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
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
    Image.fromarray(out, "RGBA").save(os.path.join(DEST_DIR, f"shadow-crown-{sid}.png"))
    return {"file": f"shadow-crown-{sid}.png", "size": [TW, TH],
            "origin": [float(tbx - minx), float(tby - miny)], "crown": crown}


def main():
    meta = {}
    for sid, (fn, ax, ay) in SPRITES.items():
        meta[sid] = build(sid, fn, ax, ay)
        print(sid, meta[sid]["size"], [round(v, 1) for v in meta[sid]["origin"]])
    json.dump(meta, open(os.path.join(DEST_DIR, "shadow-crown-meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()