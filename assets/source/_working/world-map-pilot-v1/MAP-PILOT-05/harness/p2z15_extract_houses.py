#!/usr/bin/env python3
"""Deterministic whole-house extraction probes for MAP-PILOT-05 p2z15.

The first run creates coordinate grids for manual mask selection. Once
polygons are filled into CANDIDATES, the same script creates RGBA cutouts,
neutral-background reviews, mask overlays and provenance JSON.

The source demo has unverified rights. Outputs are CANDIDATE derivatives, not
approved game assets.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
OUT = ROOT / "validation" / "buildings-p2z15"
REFERENCE_DIR = OUT / "reference"
CUTOUT_DIR = OUT / "cutouts"
REVIEWS_DIR = OUT / "reviews"

SOURCE_SIZE = (1942, 1214)
SOURCE_SHA256 = "dce191fca0efcebb520f1f5e93e540eb5ead8f864ab3f3a488731842872d9ad0"

# Rough observation windows. Tight extraction boxes and polygons are added
# after reading the generated coordinate grids.
GRID_TARGETS = [
    {
        "slug": "village-wide",
        "box": (1035, 395, 1445, 770),
        "step": 25,
        "scale": 3,
    },
    {
        "slug": "west-brown-fine",
        "box": (1088, 558, 1168, 634),
        "step": 5,
        "scale": 10,
    },
    {
        "slug": "central-red-fine",
        "box": (1132, 598, 1224, 678),
        "step": 5,
        "scale": 10,
    },
    {
        "slug": "east-gable-fine",
        "box": (1310, 516, 1402, 594),
        "step": 5,
        "scale": 10,
    },
]

# Manual deterministic masks from the coordinate grids. Polygon coordinates
# are absolute source pixels. contact is normalized inside the tight box.
CANDIDATES: list[dict] = [
    {
        "slug": "west-brown",
        "box": (1088, 558, 1168, 634),
        "polygon": [
            (1105, 568), (1129, 578), (1146, 590), (1150, 600),
            (1143, 609), (1130, 614), (1114, 609), (1097, 601),
            (1090, 590), (1097, 577),
        ],
        "contact": (0.45, 0.72),
        "screen_front": "lower-left / south-facing wall read; exact planar yaw OPEN",
        "cutout_verdict": "FAIL",
        "reference_verdict": "CONDITIONAL",
        "status": "FAIL_AS_CLEAN_SPRITE__CONDITIONAL_AS_PROPORTION_REFERENCE",
        "notes": "Large roof and wall mass are readable, but the lower porch, yard objects and baked shadow merge into the ground.",
    },
    {
        "slug": "central-red",
        "box": (1132, 598, 1224, 678),
        "polygon": [
            (1158, 609), (1184, 627), (1195, 639), (1190, 650),
            (1177, 657), (1160, 656), (1148, 648), (1142, 637),
            (1141, 628), (1150, 616),
        ],
        "contact": (0.34, 0.72),
        "screen_front": "lower-left light wall and lower-right gable; exact planar yaw OPEN",
        "cutout_verdict": "FAIL",
        "reference_verdict": "CONDITIONAL",
        "status": "FAIL_AS_CLEAN_SPRITE__CONDITIONAL_AS_PROPORTION_REFERENCE",
        "notes": "Compact isolated silhouette, but roof/wall edges are soft and the right side merges with a tree/shrub shadow.",
    },
    {
        "slug": "east-gable",
        "box": (1310, 516, 1402, 594),
        "polygon": [
            (1348, 537), (1356, 547), (1375, 536), (1381, 538),
            (1390, 551), (1389, 566), (1383, 575), (1370, 580),
            (1348, 580), (1331, 573), (1323, 562), (1322, 553),
            (1332, 546), (1342, 544),
        ],
        "contact": (0.50, 0.82),
        "screen_front": "lower facade and central gable; attached left wing; exact planar yaw OPEN",
        "cutout_verdict": "FAIL",
        "reference_verdict": "CONDITIONAL",
        "status": "FAIL_AS_CLEAN_SPRITE__CONDITIONAL_AS_PROPORTION_REFERENCE",
        "notes": "Distinctive roof silhouette, but the curved eaves and attached wing make a clean reusable outline harder.",
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def draw_grid(source: Image.Image, target: dict) -> Image.Image:
    box = target["box"]
    step = int(target["step"])
    scale = int(target["scale"])
    crop = source.crop(box).convert("RGB")
    enlarged = crop.resize(
        (crop.width * scale, crop.height * scale),
        Image.Resampling.NEAREST,
    )
    draw = ImageDraw.Draw(enlarged, "RGBA")
    font = load_font(max(11, int(scale * 1.7)))

    x0, y0, x1, y1 = box
    first_x = ((x0 + step - 1) // step) * step
    first_y = ((y0 + step - 1) // step) * step

    for x in range(first_x, x1 + 1, step):
        px = (x - x0) * scale
        major = x % 10 == 0
        color = (255, 72, 64, 170 if major else 70)
        width = 2 if major else 1
        draw.line([(px, 0), (px, enlarged.height)], fill=color, width=width)
        if major:
            label = str(x)
            draw.rectangle((px + 2, 2, px + 44, 17 + int(scale * 1.5)), fill=(0, 0, 0, 160))
            draw.text((px + 4, 3), label, fill=(255, 230, 120, 255), font=font)

    for y in range(first_y, y1 + 1, step):
        py = (y - y0) * scale
        major = y % 10 == 0
        color = (255, 72, 64, 170 if major else 70)
        width = 2 if major else 1
        draw.line([(0, py), (enlarged.width, py)], fill=color, width=width)
        if major:
            label = str(y)
            draw.rectangle((2, py + 2, 48, py + 17 + int(scale * 1.5)), fill=(0, 0, 0, 160))
            draw.text((4, py + 3), label, fill=(255, 230, 120, 255), font=font)

    draw.rectangle((0, 0, enlarged.width - 1, enlarged.height - 1), outline=(255, 255, 255, 220), width=3)
    return enlarged


def checkerboard(size: tuple[int, int], cell: int = 12) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size, (235, 235, 235))
    draw = ImageDraw.Draw(image)
    for y in range(0, height, cell):
        for x in range(0, width, cell):
            if ((x // cell) + (y // cell)) % 2:
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill=(190, 190, 190))
    return image


def polygon_mask(size: tuple[int, int], polygon: Iterable[tuple[int, int]], origin: tuple[int, int]) -> Image.Image:
    ox, oy = origin
    local = [(x - ox, y - oy) for x, y in polygon]
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(local, fill=255)
    return mask


def make_candidate(source: Image.Image, candidate: dict) -> dict:
    slug = candidate["slug"]
    box = tuple(candidate["box"])
    polygon = [tuple(p) for p in candidate["polygon"]]
    crop = source.crop(box).convert("RGBA")
    mask = polygon_mask(crop.size, polygon, box[:2])

    cutout = crop.copy()
    cutout.putalpha(mask)

    cutout_path = CUTOUT_DIR / f"{slug}-cutout.png"
    cutout.save(cutout_path)

    checker = checkerboard(crop.size)
    checker.paste(cutout, (0, 0), cutout)
    checker_path = REVIEWS_DIR / f"{slug}-checker.png"
    checker.save(checker_path)

    overlay = crop.convert("RGB")
    draw = ImageDraw.Draw(overlay, "RGBA")
    local_poly = [(x - box[0], y - box[1]) for x, y in polygon]
    draw.polygon(local_poly, outline=(255, 64, 48, 255), width=2)
    contact = candidate.get("contact")
    if contact:
        cx = int(contact[0] * crop.width)
        cy = int(contact[1] * crop.height)
        draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(64, 180, 255, 255), outline=(255, 255, 255, 255), width=2)
        draw.line((cx - 12, cy, cx + 12, cy), fill=(64, 180, 255, 255), width=2)
        draw.line((cx, cy - 12, cx, cy + 12), fill=(64, 180, 255, 255), width=2)
    overlay_path = REVIEWS_DIR / f"{slug}-mask-overlay.png"
    overlay.save(overlay_path)
    overlay_zoom = overlay.resize((overlay.width * 6, overlay.height * 6), Image.Resampling.NEAREST)
    overlay_zoom_path = REVIEWS_DIR / f"{slug}-mask-overlay-6x.png"
    overlay_zoom.save(overlay_zoom_path)

    zoom_scale = 6
    zoom = checker.resize((crop.width * zoom_scale, crop.height * zoom_scale), Image.Resampling.NEAREST)
    zoom_path = REVIEWS_DIR / f"{slug}-checker-6x.png"
    zoom.save(zoom_path)

    return {
        "slug": slug,
        "status": candidate.get("status", "CANDIDATE"),
        "cutout_verdict": candidate.get("cutout_verdict"),
        "reference_verdict": candidate.get("reference_verdict"),
        "box": list(box),
        "polygon": [[x, y] for x, y in polygon],
        "contact_normalized": contact,
        "screen_front": candidate.get("screen_front"),
        "notes": candidate.get("notes", ""),
        "cutout_path": cutout_path.relative_to(ROOT).as_posix(),
        "checker_path": checker_path.relative_to(ROOT).as_posix(),
        "overlay_path": overlay_path.relative_to(ROOT).as_posix(),
        "overlay_zoom_path": overlay_zoom_path.relative_to(ROOT).as_posix(),
        "zoom_path": zoom_path.relative_to(ROOT).as_posix(),
        "sha256": sha256_file(cutout_path),
        "size": [crop.width, crop.height],
    }


def build_contact_sheet(records: list[dict]) -> Path:
    cell_w, cell_h = 470, 380
    row_h = cell_h + 70
    sheet = Image.new("RGB", (1040, 100 + len(records) * row_h), (28, 28, 28))
    draw = ImageDraw.Draw(sheet)
    title_font = load_font(28)
    label_font = load_font(18)
    small_font = load_font(15)

    draw.text((24, 20), "p2z15 manual mask extraction: overlay | checker", fill=(245, 245, 245), font=title_font)
    draw.text((24, 58), "CANDIDATE ONLY - low source resolution, soft edges and ground-color bleed remain", fill=(230, 190, 120), font=label_font)

    for idx, record in enumerate(records):
        top = 92 + idx * row_h
        draw.text((24, top), f"{record['slug']}  /  {record['status']}", fill=(255, 220, 130), font=label_font)
        draw.text((24, top + 24), record.get("screen_front", ""), fill=(190, 210, 230), font=small_font)

        for col, key in enumerate(("overlay_zoom_path", "zoom_path")):
            image = Image.open(ROOT / record[key]).convert("RGB")
            image.thumbnail((cell_w, cell_h), Image.Resampling.NEAREST)
            x = 30 + col * 500 + (cell_w - image.width) // 2
            y = top + 52 + (cell_h - image.height) // 2
            sheet.paste(image, (x, y))
            draw.rectangle((x, y, x + image.width - 1, y + image.height - 1), outline=(90, 90, 90), width=1)

    path = REVIEWS_DIR / "p2z15-mask-cutout-compare.png"
    sheet.save(path, optimize=True)
    return path


def main() -> None:
    for directory in (REFERENCE_DIR, CUTOUT_DIR, REVIEWS_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    source = Image.open(DEMO).convert("RGB")
    if source.size != SOURCE_SIZE:
        raise RuntimeError(f"unexpected demo size {source.size}; expected {SOURCE_SIZE}")
    actual_sha = sha256_file(DEMO)
    if actual_sha != SOURCE_SHA256:
        raise RuntimeError(f"demo SHA changed: {actual_sha}")

    grid_records = []
    for target in GRID_TARGETS:
        image = draw_grid(source, target)
        path = REFERENCE_DIR / f"grid-{target['slug']}.png"
        image.save(path, optimize=True)
        grid_records.append({
            "slug": target["slug"],
            "box": list(target["box"]),
            "grid_step_source_px": target["step"],
            "scale": target["scale"],
            "path": path.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(path),
        })
        print(f"OK grid {path.name}")

    candidate_records = [make_candidate(source, item) for item in CANDIDATES]
    review_sheet = build_contact_sheet(candidate_records)
    print(f"OK {review_sheet.relative_to(ROOT).as_posix()}")

    provenance = {
        "schema": "map-pilot-05-p2z15-extract-provenance-v1",
        "status": "USER_PROVIDED_INTERNAL_REFERENCE_DERIVATIVE_CANDIDATE",
        "rights_note": "Manual deterministic masks and cutouts from the user-provided demo. Rights and derivative-use permission remain unverified; not an approved asset.",
        "source_path": DEMO.relative_to(ROOT).as_posix(),
        "source_sha256": actual_sha,
        "source_width": source.width,
        "source_height": source.height,
        "grid_targets": grid_records,
        "review_sheet": review_sheet.relative_to(ROOT).as_posix(),
        "candidates": candidate_records,
    }
    path = REFERENCE_DIR / "p2z15-extract-provenance.json"
    path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {path.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
