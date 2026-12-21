#!/usr/bin/env python3
"""Archive deterministic p2z16 Godot house-only screenshots and zoom crops.

The harness renders at 1280x720. Crop boxes below are in that reference
resolution and scaled if the output image size changes.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "harness" / "godot-harness-p2z16-house-only"
SHOTS = HARNESS / "shots"
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
OUT = ROOT / "validation" / "godot" / "p2z16-m8-house-only"

SHOT_KEYS = [
    "map-fit",
    "out-2x",
    "village",
    "village-wide",
    "field-upper",
    "river-bank",
]

# Source demo is 1942x1214; this is the dense river-village core used by p2z14/p2z15.
DEMO_BOX = (1035, 470, 1435, 705)

# Crops from m8-p2z16-baseline-village.png at 1280x720.
DETAIL_CROPS = {
    "south-row": (300, 385, 850, 510),
    "ne-row": (760, 215, 980, 340),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def scaled_box(box: tuple[int, int, int, int], src_w: int, src_h: int) -> tuple[int, int, int, int]:
    sx = src_w / 1280.0
    sy = src_h / 720.0
    x0, y0, x1, y1 = box
    return (round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy))


def label_panel(image: Image.Image, title: str) -> Image.Image:
    pad = 10
    title_h = 28
    canvas = Image.new("RGB", (image.width + pad * 2, image.height + title_h + pad * 2), (245, 241, 232))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 8), title, fill=(45, 35, 28))
    canvas.paste(image, (pad, title_h + pad))
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "demo_source": str(DEMO.relative_to(ROOT)).replace("\\", "/"),
        "demo_box_1942x1214": list(DEMO_BOX),
        "detail_crop_boxes_1280x720": {k: list(v) for k, v in DETAIL_CROPS.items()},
        "files": [],
    }

    def record(path: Path, source: Path, note: str) -> None:
        manifest["files"].append(  # type: ignore[union-attr]
            {
                "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "source": str(source.relative_to(ROOT)).replace("\\", "/"),
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
                "note": note,
            }
        )

    # Copy all six deterministic harness views.
    for key in SHOT_KEYS:
        name = f"m8-p2z16-baseline-{key}.png"
        src = SHOTS / name
        dst = OUT / name
        shutil.copy2(src, dst)
        record(dst, src, f"Godot 4.8 window render: {key}")

    demo_im = Image.open(DEMO).convert("RGB")
    demo_crop = demo_im.crop(DEMO_BOX)
    demo_zoom = demo_crop.resize((demo_crop.width * 3, demo_crop.height * 3), Image.Resampling.LANCZOS)
    demo_path = OUT / "demo-village-core-3x.png"
    demo_zoom.save(demo_path)
    record(demo_path, DEMO, "3x LANCZOS crop of archived hand-painted demo")

    village_path = SHOTS / "m8-p2z16-baseline-village.png"
    village_im = Image.open(village_path).convert("RGB")
    for name, box in DETAIL_CROPS.items():
        crop = village_im.crop(scaled_box(box, village_im.width, village_im.height))
        zoom = crop.resize((crop.width * 4, crop.height * 4), Image.Resampling.NEAREST)
        dst = OUT / f"p2z16-{name}-4x.png"
        zoom.save(dst)
        record(dst, village_path, "4x nearest-neighbor detail crop")

    # Two-panel comparison at a common display height.
    wide_path = OUT / "m8-p2z16-baseline-village-wide.png"
    wide_im = Image.open(wide_path).convert("RGB")
    panel_h = 520
    demo_panel = demo_zoom.resize(
        (round(demo_zoom.width * panel_h / demo_zoom.height), panel_h), Image.Resampling.LANCZOS
    )
    wide_panel = wide_im.resize(
        (round(wide_im.width * panel_h / wide_im.height), panel_h), Image.Resampling.LANCZOS
    )
    left = label_panel(demo_panel, "demo core / visual target")
    right = label_panel(wide_panel, "p2z16 baseline / placeholder terrain + p2z11 house geometry")
    sheet = Image.new("RGB", (left.width + right.width + 24, max(left.height, right.height) + 20), (226, 218, 205))
    sheet.paste(left, (10, 10))
    sheet.paste(right, (left.width + 14, 10))
    sheet_path = OUT / "p2z16-demo-vs-baseline.png"
    sheet.save(sheet_path)
    record(sheet_path, village_path, "demo and p2z16 village-wide comparison sheet")

    manifest_path = OUT / "p2z16-evidence-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(manifest['files'])} images and {manifest_path.name}")


if __name__ == "__main__":
    main()
