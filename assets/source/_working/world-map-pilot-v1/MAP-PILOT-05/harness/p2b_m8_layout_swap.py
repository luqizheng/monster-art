# -*- coding: utf-8 -*-
"""P2b 全林 3/4 视角探针布局：在 seed 20261222 现役布局上确定性替换（CANDIDATE）。

替换规则（从原始 M8 布局一次性生成，不依赖 p2-m8 中间文件）：
  - 阔叶 a/b/c/d：文件顺序每 3 棵取 1 棵，交替 3q-b / 3q-c（沿用 P2 整林口径）；
  - 针叶 a/b → 3q-a / 3q-b（全部替换）；
  - 林团 c → 3q-c（全部替换）；
  - 灌木 e → 3q-e（全部替换）；灌木 d、岩石堆 f 保留俯视模板；
  - 所有新 3q 模板 rot=0（树干/冠形朝向固定朝南），保留原 scale/tint/flip/位置。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "M8-FOREST", "validation", "forest-layout.json")
DST = r"D:\kudi-godot\map-pilot05-p2b-m8-harness\forest-layout.json"
OUT_STATS = os.path.join(ROOT, "validation", "godot", "p2b-m8", "p2b-m8-layout-swap-stats.json")

BROAD = {"l3-tree-broadleaf-a", "l3-tree-broadleaf-b",
         "l3-tree-broadleaf-c", "l3-tree-broadleaf-d"}
CONIFER_MAP = {"l3-tree-conifer-a": "l3-tree-conifer-3q-a",
               "l3-tree-conifer-b": "l3-tree-conifer-3q-b"}
CLUSTER = "l3-forest-cluster-c"
CLUSTER_3Q = "l3-forest-cluster-3q-c"
BUSH_E = "l3-bush-cluster-e"
BUSH_E_3Q = "l3-bush-3q-e"


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    sprites = data["sprites"]

    broad_idx = [i for i, p in enumerate(sprites) if p["id"] in BROAD]
    swap_broad = [i for n, i in enumerate(broad_idx) if n % 3 == 0]
    for k, i in enumerate(swap_broad):
        sprites[i]["id"] = "l3-tree-broadleaf-3q-b" if k % 2 == 0 else "l3-tree-broadleaf-3q-c"
        sprites[i]["rot"] = 0.0

    for p in sprites:
        if p["id"] in CONIFER_MAP:
            p["id"] = CONIFER_MAP[p["id"]]
            p["rot"] = 0.0
        elif p["id"] == CLUSTER:
            p["id"] = CLUSTER_3Q
            p["rot"] = 0.0
        elif p["id"] == BUSH_E:
            p["id"] = BUSH_E_3Q
            p["rot"] = 0.0

    data["note"] = ("P2b 全林 3/4 视角探针：阔叶 1/3 + 全部针叶/林团/灌木E 替换为 3q 模板，"
                    "rot=0 朝南；位置/数量/分布沿用 seed 20261222；CANDIDATE")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    json.dump(data, open(DST, "w", encoding="utf-8"), ensure_ascii=False)

    cnt = Counter(p["id"] for p in sprites)
    stats = {"schema": "p2b-m8-layout-swap-stats-v1", "status": "CANDIDATE",
             "source_layout": "M8-FOREST/validation/forest-layout.json",
             "source_seed": data.get("seed"),
             "rules": "broadleaf every 3rd → 3q-b/c; all conifer-a/b, cluster-c, bush-e → 3q; rot=0",
             "total_nodes": len(sprites), "counts_by_id": dict(cnt)}
    os.makedirs(os.path.dirname(OUT_STATS), exist_ok=True)
    json.dump(stats, open(OUT_STATS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
