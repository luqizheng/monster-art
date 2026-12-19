# -*- coding: utf-8 -*-
"""Build p2z8 house candidate contact sheets from generation records.

The sheets are review artifacts only. They do not approve the generated images.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "validation" / "buildings-p2z8"
OUT.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 16)
THUMB = 420


def build(record_name: str, sheet_name: str, title: str) -> None:
    record = json.loads((ROOT / "outputs" / record_name).read_text(encoding="utf-8"))
    rows = []
    for item in record["records"]:
        path = ROOT / item["canonical_output"]
        image = Image.open(path).convert("RGB").resize((THUMB, THUMB), Image.Resampling.LANCZOS)
        rows.append((image, f"{item['variant']} / seed {item['seed']} / {item['sha256'][:10]}"))

    cols = 2
    label_h = 28
    width = cols * THUMB + (cols + 1) * 12
    height = 34 + ((THUMB + label_h + 12) * ((len(rows) + 1) // cols))
    sheet = Image.new("RGB", (width, height), (22, 22, 22))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 8), title, fill=(240, 240, 240), font=FONT)

    for index, (image, label) in enumerate(rows):
        col = index % cols
        row = index // cols
        x = 12 + col * (THUMB + 12)
        y = 34 + row * (THUMB + label_h + 12)
        draw.text((x, y), label, fill=(225, 225, 225), font=FONT)
        sheet.paste(image, (x, y + label_h))

    target = OUT / sheet_name
    sheet.save(target)
    print(target.relative_to(ROOT))


if __name__ == "__main__":
    build(
        "generation-records-house-p2z8.json",
        "p2z8-house-r1-contact.png",
        "p2z8 R1 MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE 0.1.0 — CANDIDATE / UNREVIEWED",
    )
    build(
        "generation-records-house-p2z8-r2.json",
        "p2z8-house-r2-contact.png",
        "p2z8 R2 roof-plan rewrite 0.2.0 — CANDIDATE / UNREVIEWED",
    )
