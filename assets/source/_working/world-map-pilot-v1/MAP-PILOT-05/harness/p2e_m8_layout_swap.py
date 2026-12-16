# -*- coding: utf-8 -*-
"""P2e 碎石细碎化布局：在 P2d 全 3/4 布局上把磐石堆 F 替换为碎石 B（CANDIDATE）。

- 输入：D:/kudi-godot/map-pilot05-p2d-m8-harness/forest-layout.json（P2d 全 3/4）；
- 规则：`l3-rock-pile-3q-f` → `l3-rock-scree-3q-b`，rot=0；其余节点位置/数量/分布不变。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r"D:\kudi-godot\map-pilot05-p2d-m8-harness\forest-layout.json"
DST = r"D:\kudi-godot\map-pilot05-p2e-m8-harness\forest-layout.json"
OUT_STATS = os.path.join(ROOT, "validation", "godot", "p2e-m8", "p2e-m8-layout-swap-stats.json")

REPLACE = {"l3-rock-pile-3q-f": "l3-rock-scree-3q-b"}


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    sprites = data["sprites"]
    for p in sprites:
        if p["id"] in REPLACE:
            p["id"] = REPLACE[p["id"]]
            p["rot"] = 0.0

    data["note"] = ("P2e 碎石细碎化：磐石堆 F 替换为 l3-rock-scree-3q-b 多角小碎石；"
                    "其余沿用 P2d 全 3/4 布局；位置/数量/分布不变；CANDIDATE")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    json.dump(data, open(DST, "w", encoding="utf-8"), ensure_ascii=False)

    cnt = Counter(p["id"] for p in sprites)
    stats = {"schema": "p2e-m8-layout-swap-stats-v1", "status": "CANDIDATE",
             "source_layout": "D:/kudi-godot/map-pilot05-p2d-m8-harness/forest-layout.json (P2d)",
             "source_seed": data.get("seed"),
             "rules": "rock-pile-3q-f → rock-scree-3q-b; rot=0; other nodes unchanged",
             "total_nodes": len(sprites), "counts_by_id": dict(cnt)}
    os.makedirs(os.path.dirname(OUT_STATS), exist_ok=True)
    json.dump(stats, open(OUT_STATS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
