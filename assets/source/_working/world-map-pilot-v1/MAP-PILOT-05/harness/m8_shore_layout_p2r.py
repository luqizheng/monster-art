# -*- coding: utf-8 -*-
"""p2r 岸线专用精灵对照：复用 p2q 岸线位置，把占位灌木换成新生成的香蒲/芦苇模板（CANDIDATE）。

位置/避让/间距与 p2q 完全一致（同 seed 同采样），仅替换岸线节点精灵 id，便于在 Godot 内
对照专用芦苇精灵 vs 矮丛占位在岸线的实际观感。乔木/林团/灌木/碎石等 p2p 节点原样保留。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "M8-FOREST", "validation")

src = json.load(open(os.path.join(OUTDIR, "forest-layout-p2q.json"), encoding="utf-8"))
out = [dict(p) for p in src["sprites"]]

rng = __import__("numpy").random.default_rng(20261231)
replaced = 0
for p in out:
    if p.get("layer") == "shore":
        p["id"] = "l3-reed-cattail-a" if rng.random() < 0.45 else "l3-reed-bundle-a"
        replaced += 1

cnt = Counter(p["id"] for p in out)
stats = {"schema": "m8-forest-layout-p2r-stats-v1", "status": "CANDIDATE",
         "source_layout": "M8-FOREST/validation/forest-layout-p2q.json",
         "world": [4096, 2304], "before_p2q": len(out) - replaced, "after_p2r": len(out),
         "shore_replaced": replaced, "counts_by_id": dict(cnt),
         "note": "p2r swaps p2q shore placeholder bushes for new reed/cattail candidate sprites; positions unchanged.",
         "open_items": "新芦苇/香蒲为 AI 候选，未通过真人美术双审核；种类/密度/色板/层次待定版。"}

json.dump({"schema": "m8-forest-layout-p2r-v1", "seed": 20261231, "world": [4096, 2304],
           "note": "p2r reed/cattail candidate sprites on the p2q shore band; CANDIDATE/PROPOSED.",
           "sprites": out},
          open(os.path.join(OUTDIR, "forest-layout-p2r.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
json.dump(stats, open(os.path.join(OUTDIR, "forest-layout-p2r-stats.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({"after_p2r": len(out), "shore_replaced": replaced, "counts": dict(cnt)}, ensure_ascii=False))
