#!/usr/bin/env python3
"""Build p2z14 reference-vs-generation contact sheet."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "outputs" / "generation-records-house-p2z14.json"
OUT = ROOT / "validation" / "buildings-p2z14" / "p2z14-reference-output-compare.png"

VERDICTS = {
    "cluster-core": "CONDITIONAL cluster reference / FAIL sprite isolation",
    "south-row-single": "FAIL single-house isolation: roads + multiple houses remain",
    "east-gable-single": "FAIL single-house isolation: village context remains",
    "southwest-cottage-single": "FAIL single-house isolation: junction + yards remain",
}


def font(size: int):
    for candidate in (
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def main() -> None:
    data = json.loads(RECORD.read_text(encoding="utf-8"))
    records = sorted(data["records"], key=lambda r: r["seed"])
    thumb = 440
    label_h = 54
    col_w = thumb + 28
    row_h = thumb * 2 + label_h * 3 + 36
    sheet = Image.new("RGB", (col_w * len(records), row_h), (28, 28, 28))
    draw = ImageDraw.Draw(sheet)
    title_font = font(22)
    small = font(17)

    for idx, record in enumerate(records):
        x = 14 + idx * col_w
        ref_path = ROOT / record["reference"]["local_path"]
        out_path = ROOT / record["canonical_output"]
        ref = Image.open(ref_path).convert("RGB").resize((thumb, thumb), Image.Resampling.LANCZOS)
        gen = Image.open(out_path).convert("RGB").resize((thumb, thumb), Image.Resampling.LANCZOS)

        y = 34
        draw.text((x, y), f"REF {record['variant']}", fill=(235, 235, 235), font=title_font)
        sheet.paste(ref, (x, y + 28))
        y2 = y + 28 + thumb + 18
        draw.text((x, y2), f"OUT seed={record['seed']}", fill=(235, 235, 235), font=title_font)
        sheet.paste(gen, (x, y2 + 28))
        verdict_y = y2 + 28 + thumb + 8
        draw.text((x, verdict_y), VERDICTS[record["variant"]], fill=(255, 196, 92), font=small)
        sha = record["sha256"][:12]
        draw.text((x, verdict_y + 22), f"sha256:{sha}", fill=(170, 170, 170), font=small)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT, optimize=True)
    print(OUT.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
