"""T2 草地 ↔ 麦田离线 CPU 过渡原型（确定性，技术验证）。

输入（均为 CANDIDATE，未批准）：
- A 侧：R2M 草地细节层 grassland-detail-bandpass-2048-sat078.png（2048²，缩放到 1024²）
- B 侧：麦田对照 field-wheat-a-r2-20261255-1024.png（1024²）

方法：垂直分区边界 + 行向平滑随机扰动；沿边界做 smoothstep 权重混合（mix 基线，
沿用探针 A/B 结论；multiply 已排除，overlay 待美术裁定）。过渡带宽为原型扫描值，
正式带宽/扰动幅度/混合曲线仍为 OPEN，见 P4-TRANSITION-SPEC.md §7。

注意：离线 CPU 合成，不构成引擎内 Shader 验证；未做 sRGB↔线性色彩空间转换。
"""
import os
import json
import hashlib

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"D:\kudi-project\monster-art"
GRASS_REL = r"assets/source/_working/world-map-pilot-v1/豆包大神/R2/grassland-detail-bandpass-2048-sat078.png"
WHEAT_REL = r"assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/field-wheat-a-r2-20261255-1024.png"
OUT_REL = r"assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/validation/transition"

SIZE = 1024
SEED = 20261215
# 原型扫描过渡带宽（px，画布 1024²）；正式值 OPEN
BANDS = [0, 16, 32, 64, 128]
# 边界扰动幅度（px），原型值；正式值 OPEN
PERTURB_PX = 48

OUT = os.path.join(ROOT, OUT_REL)
os.makedirs(OUT, exist_ok=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_1024(rel):
    img = Image.open(os.path.join(ROOT, rel)).convert("RGB")
    if img.size != (SIZE, SIZE):
        img = img.resize((SIZE, SIZE), Image.BILINEAR)
    return np.asarray(img).astype(np.float32) / 255.0


A = load_1024(GRASS_REL)
B = load_1024(WHEAT_REL)

rng = np.random.default_rng(SEED)
# 16 个控制点做行向平滑随机游走，得到扰动边界
ctrl = rng.uniform(-PERTURB_PX, PERTURB_PX, size=16)
idx = np.linspace(0, 15, SIZE)
lo = np.floor(idx).astype(int)
hi = np.minimum(lo + 1, 15)
t = idx - lo
boundary = SIZE / 2 + (ctrl[lo] * (1 - t) + ctrl[hi] * t)

xs = np.arange(SIZE)[None, :]
dist = xs - boundary[:, None]

records = {
    "seed": SEED,
    "canvas": [SIZE, SIZE],
    "perturb_px": PERTURB_PX,
    "mix_mode": "mix",
    "color_space_note": "offline sRGB, no sRGB<->linear conversion; not engine Shader validation",
    "inputs": {
        "grass": {"path": GRASS_REL, "sha256": sha256_file(os.path.join(ROOT, GRASS_REL))},
        "wheat": {"path": WHEAT_REL, "sha256": sha256_file(os.path.join(ROOT, WHEAT_REL))},
    },
    "variants": [],
}

panels = []
for bw in BANDS:
    if bw == 0:
        alpha = (dist > 0).astype(np.float32)
        label = "band 0 (hard seam)"
    else:
        tt = np.clip(dist / (2 * bw) + 0.5, 0.0, 1.0)
        alpha = tt * tt * (3 - 2 * tt)  # smoothstep
        label = f"band {bw}px"
    comp = A * (1 - alpha[..., None]) + B * alpha[..., None]
    u8 = np.clip(comp * 255.0, 0, 255).astype(np.uint8)

    fname = f"t2-band{bw:03d}.png"
    fpath = os.path.join(OUT, fname)
    Image.fromarray(u8).save(fpath)

    lum = 0.299 * u8[..., 0] + 0.587 * u8[..., 1] + 0.114 * u8[..., 2]
    left = lum[:, : max(0, int(boundary.max()) - 128)]
    right = lum[:, min(SIZE, int(boundary.min()) + 128):]
    records["variants"].append({
        "band_px": bw,
        "file": os.path.join(OUT_REL, fname).replace("\\", "/"),
        "size_bytes": os.path.getsize(fpath),
        "sha256": sha256_file(fpath),
        "lum_mean": round(float(lum.mean()), 2),
        "lum_sd": round(float(lum.std()), 2),
        "left_strip_mean": round(float(left.mean()), 2),
        "left_strip_sd": round(float(left.std()), 2),
        "right_strip_mean": round(float(right.mean()), 2),
        "right_strip_sd": round(float(right.std()), 2),
    })

    panel = Image.fromarray(u8).resize((320, 320), Image.BILINEAR)
    panels.append((label, panel))

# 对照总览图：5 档带宽横排，顶部标注
sheet_w = 320 * len(panels)
sheet = Image.new("RGB", (sheet_w, 344), (24, 24, 24))
draw = ImageDraw.Draw(sheet)
for i, (label, panel) in enumerate(panels):
    sheet.paste(panel, (i * 320, 24))
    draw.text((i * 320 + 8, 6), label, fill=(235, 235, 235))
sheet_path = os.path.join(OUT, "t2-transition-sheet.png")
sheet.save(sheet_path)
records["sheet"] = os.path.join(OUT_REL, "t2-transition-sheet.png").replace("\\", "/")
records["sheet_sha256"] = sha256_file(sheet_path)

with open(os.path.join(OUT, "t2-transition-stats.json"), "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

for v in records["variants"]:
    print(f"band {v['band_px']:3d}px: lum {v['lum_mean']}/{v['lum_sd']}  L {v['left_strip_mean']}/{v['left_strip_sd']}  R {v['right_strip_mean']}/{v['right_strip_sd']}")
print("sheet:", sheet_path)
