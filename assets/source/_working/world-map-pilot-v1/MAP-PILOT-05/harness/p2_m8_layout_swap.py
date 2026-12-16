# -*- coding: utf-8 -*-
"""P2 视角探针：把现役 M8 布局中约 1/3 阔叶树确定性替换为 3/4 鸟瞰新模板（CANDIDATE）。

- 源布局：M8-FOREST/validation/forest-layout.json（seed 20261222，770 节点，位置/数量/分布不变）；
- 仅替换阔叶 a/b/c/d：文件顺序每 3 棵取 1 棵，交替给 3q-b / 3q-c；
- 新模板树干朝南：rot 强制 0；保留原 scale/tint/flip/位置；其余节点原样保留；
- 输出到 P2 harness 的 forest-layout.json，并回写一份替换统计 JSON。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_LAYOUT = os.path.join(ROOT, "M8-FOREST", "validation", "forest-layout.json")
DST_LAYOUT = r"D:\kudi-godot\map-pilot05-p2-m8-harness\forest-layout.json"
DST_STATS = os.path.join(ROOT, "validation", "godot", "p2-m8", "p2-m8-layout-swap-stats.json")

BROADLEAF = {"l3-tree-broadleaf-a", "l3-tree-broadleaf-b",
             "l3-tree-broadleaf-c", "l3-tree-broadleaf-d"}
NEW_B = "l3-tree-broadleaf-3q-b"
NEW_C = "l3-tree-broadleaf-3q-c"


def main():
    with open(SRC_LAYOUT, encoding="utf-8") as f:
        data = json.load(f)
    sprites = data["sprites"]

    broad_idx = [i for i, p in enumerate(sprites) if p["id"] in BROADLEAF]
    swap_idx = [i for n, i in enumerate(broad_idx) if n % 3 == 0]

    b_ct = c_ct = 0
    for k, i in enumerate(swap_idx):
        sid = NEW_B if k % 2 == 0 else NEW_C
        if sid == NEW_B:
            b_ct += 1
        else:
            c_ct += 1
        p = sprites[i]
        p["id"] = sid
        p["rot"] = 0.0  # 3/4 模板树干朝南，禁止随机旋转
        # flip_h 仅水平镜像，树干仍朝南，保留

    data["note"] = ("P2 视角探针：1/3 阔叶确定性替换为 3q-b/3q-c（rot=0，树干朝南）；"
                    "位置/数量/分布沿用 seed 20261222 现役布局；CANDIDATE")

    os.makedirs(os.path.dirname(DST_LAYOUT), exist_ok=True)
    with open(DST_LAYOUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

    cnt = Counter(p["id"] for p in sprites)
    stats = {
        "schema": "p2-m8-layout-swap-stats-v1",
        "status": "CANDIDATE",
        "source_layout": "M8-FOREST/validation/forest-layout.json",
        "source_seed": data.get("seed"),
        "swap_rule": "broadleaf file-order, every 3rd; alternate 3q-b/3q-c; rot=0",
        "total_nodes": len(sprites),
        "broadleaf_source": len(broad_idx),
        "swapped_total": len(swap_idx),
        "swapped_3q_b": b_ct,
        "swapped_3q_c": c_ct,
        "counts_by_id": dict(cnt),
    }
    os.makedirs(os.path.dirname(DST_STATS), exist_ok=True)
    with open(DST_STATS, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
