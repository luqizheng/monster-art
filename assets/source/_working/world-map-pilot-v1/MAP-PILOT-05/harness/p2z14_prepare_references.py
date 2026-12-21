#!/usr/bin/env python3
"""Prepare deterministic tight demo crops for MAP-PILOT-05 p2z14.

The source demo is a user-provided internal reference with unverified
commercial/training rights. Crops remain CANDIDATE reference images and are
not approved game assets.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
OUT_DIR = ROOT / "validation" / "buildings-p2z14" / "reference"

# Coordinates are in the archived 1942x1214 source, origin top-left.
CROPS = [
    {
        "slug": "village-core",
        "box": (1078, 420, 1428, 770),
        "purpose": "Compact village composition, roof proportion and yard density.",
    },
    {
        "slug": "south-row",
        "box": (1052, 552, 1352, 852),
        "purpose": "South-facing row houses, eaves, walls and entrance paths.",
    },
    {
        "slug": "east-gables",
        "box": (1258, 424, 1478, 644),
        "purpose": "Eastern gable silhouettes and roof pitch.",
    },
    {
        "slug": "southwest-cottage",
        "box": (1070, 584, 1250, 764),
        "purpose": "Tight single-cottage test with minimal neighboring context.",
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_font(size: int):
    for candidate in (
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source = Image.open(DEMO).convert("RGB")
    if source.size != (1942, 1214):
        raise RuntimeError(f"unexpected demo size {source.size}; verify crop coordinates")

    font = load_font(24)
    small_font = load_font(18)
    overview = source.copy()
    draw = ImageDraw.Draw(overview)
    records = []
    thumbs = []

    for crop in CROPS:
        box = crop["box"]
        if box[2] - box[0] != box[3] - box[1]:
            raise RuntimeError(f"{crop['slug']} crop is not square: {box}")
        draw.rectangle(box, outline=(255, 64, 48), width=5)
        draw.text((box[0] + 8, max(0, box[1] - 30)), crop["slug"], fill=(255, 80, 64), font=font)

        patch = source.crop(box)
        resized = patch.resize((1024, 1024), Image.Resampling.LANCZOS)
        out_name = f"ref-{crop['slug']}-1024.png"
        out_path = OUT_DIR / out_name
        resized.save(out_path, optimize=True)
        thumbs.append((crop["slug"], resized.resize((420, 420), Image.Resampling.LANCZOS)))
        records.append({
            "slug": crop["slug"],
            "path": out_path.relative_to(ROOT).as_posix(),
            "source_path": DEMO.relative_to(ROOT).as_posix(),
            "source_sha256": sha256_file(DEMO),
            "source_width": source.width,
            "source_height": source.height,
            "crop_box": list(box),
            "crop_source_size": box[2] - box[0],
            "derived_size": [1024, 1024],
            "sha256": sha256_file(out_path),
            "purpose": crop["purpose"],
        })
        print(f"OK {out_name} {box}")

    overview_path = OUT_DIR / "p2z14-crop-boxes.png"
    overview.resize((1280, 800), Image.Resampling.LANCZOS).save(overview_path, optimize=True)

    sheet = Image.new("RGB", (900, 900), (32, 32, 32))
    sheet_draw = ImageDraw.Draw(sheet)
    for idx, (slug, thumb) in enumerate(thumbs):
        x = 20 + (idx % 2) * 440
        y = 50 + (idx // 2) * 430
        sheet.paste(thumb, (x, y))
        sheet_draw.text((x, y - 30), slug, fill=(240, 240, 240), font=font)
    contact_path = OUT_DIR / "p2z14-reference-contact.png"
    sheet.save(contact_path, optimize=True)

    provenance = {
        "schema": "map-pilot-05-p2z14-reference-provenance-v1",
        "status": "USER_PROVIDED_INTERNAL_REFERENCE_DERIVATIVE",
        "rights_note": "Cropped from the user-provided demo. AI-generation watermark and unverified commercial/training/redistribution rights remain; not an approved asset.",
        "overview": overview_path.relative_to(ROOT).as_posix(),
        "contact_sheet": contact_path.relative_to(ROOT).as_posix(),
        "crops": records,
    }
    prov_path = OUT_DIR / "p2z14-reference-provenance.json"
    prov_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {contact_path.name}")
    print(f"OK {prov_path.name}")


if __name__ == "__main__":
    main()
