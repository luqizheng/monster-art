"""R2M 三层材质离线混合对比（确定性，CPU）。

输入：R2M 唯一低频底图 4096x2304 + 中景细节层 2048²（近景层为同图 1/4 缩放）。
输出：三种混合的合成图，用于在 Godot harness 之前先隔离混合方式的观感差异。

注意：本脚本是 CPU 离线复现，不构成引擎内 Shader 验证；正式接入的 overlay/multiply
与 sRGB/线性空间处理仍是未完成门禁。
"""
import os
import numpy as np
from PIL import Image

SRC = r"D:\kudi-godot\map-pilot05-shader-harness\tex"
OUT = r"D:\kudi-godot\map-pilot05-shader-harness\composites"
os.makedirs(OUT, exist_ok=True)

base = np.asarray(Image.open(os.path.join(SRC, "r2-base-4096x2304.png")).convert("RGB")).astype(np.float32) / 255.0
detail = np.asarray(Image.open(os.path.join(SRC, "r2-detail-2048.png")).convert("RGB")).astype(np.float32) / 255.0

H, W = base.shape[:2]
# 中景层：2048 平铺到全幅
mid = np.tile(detail, (H // 2048 + 1, W // 2048 + 1, 1))[:H, :W]
# 近景层：同图 1/4 缩放（周期 512）再平铺
fine_small = np.asarray(Image.fromarray((detail * 255).astype(np.uint8)).resize((512, 512), Image.BILINEAR)).astype(np.float32) / 255.0
fine = np.tile(fine_small, (H // 512 + 1, W // 512 + 1, 1))[:H, :W]


def mix(a, b, alpha):
    return a * (1.0 - alpha) + b * alpha


def overlay(a, b):
    lo = 2.0 * a * b
    hi = 1.0 - 2.0 * (1.0 - a) * (1.0 - b)
    return np.where(a <= 0.5, lo, hi)


def multiply(a, b):
    return a * b


variants = {
    "alpha": lambda: mix(mix(base, mid, 0.85), fine, 0.40),
    "overlay": lambda: overlay(overlay(base, mid), fine),
    "multiply": lambda: multiply(multiply(base, mid), fine),
}

for name, fn in variants.items():
    img = np.clip(fn() * 255.0, 0, 255).astype(np.uint8)
    out = os.path.join(OUT, f"r2m-{name}-composite.png")
    Image.fromarray(img).save(out)
    lum = 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]
    print(f"{name}: saved {out}  mean={lum.mean():.1f} sd={lum.std():.2f}")
