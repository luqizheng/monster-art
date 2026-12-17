# -*- coding: utf-8 -*-
"""p2t 阴影暗斑贴图生成（PROPOSED）：平台型径向暗斑（中心 42% 半径满强度、外圈 smoothstep 羽化）。

输出 128×128 RGBA：RGB 全白（着色器用 alpha 做强度，颜色走乘色 tint），alpha = 平台+羽化。
确定性生成，便于复现；重跑覆盖同名文件。
"""
import os
import numpy as np
from PIL import Image

DEST = r"D:\kudi-godot\map-pilot05-p2t-m8-harness\textures\shadow-blob-plateau.png"


def main(dest: str = DEST, n: int = 128, plateau: float = 0.42):
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2.0
    r = np.sqrt(((xs - c) / (n / 2.0)) ** 2 + ((ys - c) / (n / 2.0)) ** 2)
    t = np.clip((1.0 - r) / (1.0 - plateau), 0.0, 1.0)
    a = (t * t * (3.0 - 2.0 * t) * 255.0).astype(np.uint8)
    img = np.zeros((n, n, 4), dtype=np.uint8)
    img[..., :3] = 255
    img[..., 3] = a
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    Image.fromarray(img, "RGBA").save(dest)
    print("written", dest, "center_alpha", int(a[n // 2, n // 2]))


if __name__ == "__main__":
    main()