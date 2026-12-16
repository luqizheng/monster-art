# -*- coding: utf-8 -*-
"""P2c 全林 3/4 收尾布局：在 seed 20261222 现役布局上确定性替换（CANDIDATE）。

在 P2b 规则基础上，灌木 D、岩石堆 F 也替换为 3/4 版本：
  - 阔叶：每 3 棵取 1 → 3q-b / 3q-c；
  - 针叶 A/B、林团 C、灌木 E、灌木 D、岩石堆 F → 对应 3q 版本（全部替换）；
  - 新 3q 模板 rot=0，保留原 scale/tint/flip/位置。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "M8-FOREST", "validation", "forest-layout.json")
DST = r"D:\kudi-godot\map-pilot05-p2c-m8-harness\forest-layout.json"
OUT_STATS = os.path.join(ROOT, "validation", "godot", "p2c-m8", "p2c-m8-layout-swap-stats.json")

BROAD = {"l3-tree-broadleaf-a", "l3-tree-broadleaf-b",
         "l3-tree-broadleaf-c", "l3-tree-broadleaf-d"}
REPLACE = {
    "l3-tree-conifer-a": "l3-tree-conifer-3q-a",
    "l3-tree-conifer-b": "l3-tree-conifer-3q-b",
    "l3-forest-cluster-c": "l3-forest-cluster-3q-c",
    "l3-bush-cluster-e": "l3-bush-3q-e",
    "l3-bush-cluster-d": "l3-bush-3q-d",
    "l3-rock-pile-f": "l3-rock-pile-3q-f",
}


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    sprites = data["sprites"]

    broad_idx = [i for i, p in enumerate(sprites) if p["id"] in BROAD]
    swap_broad = [i for n, i in enumerate(broad_idx) if n % 3 == 0]
    for k, i in enumerate(swap_broad):
        sprites[i]["id"] = "l3-tree-broadleaf-3q-b" if k % 2 == 0 else "l3-tree-broadleaf-3q-c"
        sprites[i]["rot"] = 0.0

    for p in sprites:
        if p["id"] in REPLACE:
            p["id"] = REPLACE[p["id"]]
            p["rot"] = 0.0

    data["note"] = ("P2c 全林 3/4 收尾：阔叶 1/3 + 全部针叶/林团/灌木D·E/岩石堆F 替换为 3q，"
                    "rot=0 朝南；位置/数量/分布沿用 seed 20261222；CANDIDATE")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    json.dump(data, open(DST, "w", encoding="utf-8"), ensure_ascii=False)

    cnt = Counter(p["id"] for p in sprites)
    stats = {"schema": "p2c-m8-layout-swap-stats-v1", "status": "CANDIDATE",
             "source_layout": "M8-FOREST/validation/forest-layout.json",
             "source_seed": data.get("seed"),
             "rules": "broadleaf every 3rd → 3q-b/c; all conifer/cluster/bush-d/bush-e/rock-f → 3q; rot=0",
             "total_nodes": len(sprites), "counts_by_id": dict(cnt)}
    os.makedirs(os.path.dirname(OUT_STATS), exist_ok=True)
    json.dump(stats, open(OUT_STATS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
