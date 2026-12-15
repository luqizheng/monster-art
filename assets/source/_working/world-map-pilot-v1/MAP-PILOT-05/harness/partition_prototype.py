"""探针 G：程序化地形分区最小原型（离线确定性 CPU）。

目的：验证 P4 程序化层 → 分区 mask 的接口雏形。栅格对齐主游戏既有 raster 口径
512×288（extent 4096×2304）；多倍频值噪声分区，标签为草地 / 麦田 / 裸土占位。

注意：
- 分区规则、阈值、倍频与占比全部为 PROPOSED/OPEN，须经实测与美术修订；
- 裸土为占位标签，不代表已有裸土材质（当前无候选）；
- 本脚本不生成任何地表贴图，不登记资产，不构成素材验收；
- 与主游戏 terrain.bin 无写入关系，主仓库保持只读。
"""
import os
import json
import hashlib

import numpy as np
from PIL import Image

ROOT = r"D:\kudi-project\monster-art"
OUT_REL = r"assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/validation/procedural"
OUT = os.path.join(ROOT, OUT_REL)
os.makedirs(OUT, exist_ok=True)

W, H = 512, 288
SEED = 20261215
# (格点列, 格点行, 权重)；倍频为原型初值，OPEN
OCTAVES = [(8, 5, 0.50), (16, 9, 0.30), (32, 18, 0.20)]
GRASS_THRESH = 0.52
WHEAT_THRESH = 0.55

LABELS = {"grass": 1, "wheat": 2, "soil": 3}
COLORS = {
    1: (107, 158, 69),   # 草地占位色
    2: (196, 166, 104),  # 麦田占位色
    3: (146, 124, 96),   # 裸土占位色
}

rng = np.random.default_rng(SEED)


def value_noise(cols: int, rows: int) -> np.ndarray:
    grid = rng.random((rows + 1, cols + 1))
    img = Image.fromarray((grid * 255).astype(np.uint8))
    img = img.resize((W, H), Image.BILINEAR)
    return np.asarray(img).astype(np.float32) / 255.0


def fbm() -> np.ndarray:
    acc = np.zeros((H, W), dtype=np.float32)
    total = 0.0
    for cols, rows, w in OCTAVES:
        acc += w * value_noise(cols, rows)
        total += w
    return acc / total


n_grass = fbm()
n_field = fbm()

labels = np.full((H, W), LABELS["soil"], dtype=np.int16)
labels[n_grass > GRASS_THRESH] = LABELS["grass"]
field_zone = n_grass <= GRASS_THRESH
labels[field_zone & (n_field > WHEAT_THRESH)] = LABELS["wheat"]

# 预览图
preview = np.zeros((H, W, 3), dtype=np.uint8)
for lid, rgb in COLORS.items():
    preview[labels == lid] = rgb
preview_img = Image.fromarray(preview)
preview_path = os.path.join(OUT, "partition-prototype-preview.png")
preview_img.save(preview_path)

# 标签栅格灰度 PNG（1/2/3），供渲染 harness 作为 mask 输入
mask_path = os.path.join(OUT, "partition-prototype-mask.png")
Image.fromarray(labels.astype(np.uint8), mode="L").save(mask_path)

# 逐标签 one-hot 通道 PNG：R=草地，G=麦田，B=裸土。
# 单通道索引值在线性过滤下会在非相邻标签边界产生错误中间值（如 1↔3 变 2 召唤麦田），
# 软过渡必须按独立通道分别过滤，故程序化层输出以此为准。
onehot = np.zeros((H, W, 3), dtype=np.uint8)
onehot[labels == LABELS["grass"], 0] = 255
onehot[labels == LABELS["wheat"], 1] = 255
onehot[labels == LABELS["soil"], 2] = 255
onehot_path = os.path.join(OUT, "partition-prototype-mask-onehot.png")
Image.fromarray(onehot).save(onehot_path)

total = H * W
counts = {name: int((labels == lid).sum()) for name, lid in LABELS.items()}
stats = {
    "seed": SEED,
    "grid": [W, H],
    "extent_world": [4096, 2304],
    "octaves": [{"cols": c, "rows": r, "weight": w} for c, r, w in OCTAVES],
    "thresholds": {"grass": GRASS_THRESH, "wheat": WHEAT_THRESH},
    "labels": LABELS,
    "counts": counts,
    "fractions": {k: round(v / total, 4) for k, v in counts.items()},
    "preview": os.path.join(OUT_REL, "partition-prototype-preview.png").replace("\\", "/"),
    "mask": os.path.join(OUT_REL, "partition-prototype-mask.png").replace("\\", "/"),
    "mask_onehot": os.path.join(OUT_REL, "partition-prototype-mask-onehot.png").replace("\\", "/"),
    "note": "placeholder prototype; rules/thresholds OPEN; soil label has no approved material",
}
stats_path = os.path.join(OUT, "partition-prototype-stats.json")
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

with open(preview_path, "rb") as f:
    stats["preview_sha256"] = hashlib.sha256(f.read()).hexdigest()
with open(mask_path, "rb") as f:
    stats["mask_sha256"] = hashlib.sha256(f.read()).hexdigest()
with open(onehot_path, "rb") as f:
    stats["mask_onehot_sha256"] = hashlib.sha256(f.read()).hexdigest()
with open(stats_path, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

for name, lid in LABELS.items():
    print(f"{name}: {counts[name]} ({stats['fractions'][name]*100:.1f}%)")
print("preview:", preview_path)
