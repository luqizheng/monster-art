# -*- coding: utf-8 -*-
"""p2u 阴影响应贴图（PROPOSED）：平台半径收小 + 沿光向（+x）远端渐淡。

相对 p2t 的 shadow-blob-plateau.png（平台 0.42、对称）：
- 平台 0.42 → 0.24（深色核心收紧，外圈羽化带更长）；
- 沿贴图 +x（光向远端）从 u=0.55 到 1.0 强度再降最多 40%（根深尾淡）。
输出 128×128 RGBA：RGB 全白，alpha = 强度；颜色由 shadow.gdshader 的乘色 tint 决定。
确定性生成，便于复现；重跑覆盖同名文件。
"""
import os
import numpy as np
from PIL import Image

DEST = r"D:\kudi-godot\map-pilot05-p2u-m8-harness\textures\shadow-blob-taper.png"


def main(dest: str = DEST, n: int = 128, plateau: float = 0.24, taper: float = 0.40):
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    u = (xs + 0.5) / n
    cx = (n - 1) / 2.0
    r = np.sqrt(((xs - cx) / (n / 2.0)) ** 2 + ((ys - cx) / (n / 2.0)) ** 2)
    t = np.clip((1.0 - r) / (1.0 - plateau), 0.0, 1.0)
    a = t * t * (3.0 - 2.0 * t)
    s = np.clip((u - 0.55) / 0.45, 0.0, 1.0)
    s = s * s * (3.0 - 2.0 * s)
    a = a * (1.0 - taper * s)
    img = np.zeros((n, n, 4), dtype=np.uint8)
    img[..., :3] = 255
    img[..., 3] = (a * 255.0).astype(np.uint8)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    Image.fromarray(img, "RGBA").save(dest)
    print("written", dest, "center_alpha", int(img[n // 2, n // 2, 3]), "tail_alpha", int(img[n // 2, int(0.9 * n), 3]))


if __name__ == "__main__":
    main()