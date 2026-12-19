#!/usr/bin/env python3
"""R2 launcher for p2z8 top-down house roof-plan candidates.

Reuses the ComfyUI polling/download logic in submit_house_p2z8.py while
pointing at prompt v0.2.0 and the R2 seed block.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("submit_house_p2z8", HERE / "submit_house_p2z8.py")
house = importlib.util.module_from_spec(spec)
spec.loader.exec_module(house)

house.PROMPT_VERSION = "0.2.0"
house.PROMPT_FILE = "prompts/buildings/top-down-village-house-sprite-v0.2.md"
house.PROMPT_MD = house.REPO / house.PROMPT_FILE
house.RECORD = house.OUT_DIR / "generation-records-house-p2z8-r2.json"
house.CLIENT_ID = "map-pilot-05-p2z8-r2"
house.VARIANTS = [
    {"slug": "rect-tile", "seed": 20261301, "heading": "### 4.1"},
    {"slug": "rect-shingle", "seed": 20261302, "heading": "### 4.2"},
    {"slug": "rect-thatch", "seed": 20261303, "heading": "### 4.3"},
    {"slug": "lwing-tile", "seed": 20261304, "heading": "### 4.4"},
]

if __name__ == "__main__":
    house.main()
