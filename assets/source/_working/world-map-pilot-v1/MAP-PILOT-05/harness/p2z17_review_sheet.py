#!/usr/bin/env python3
"""Archive p2z17 proportion/material renders and deterministic comparisons."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
P16 = ROOT / "harness" / "godot-harness-p2z16-house-only"
P17 = ROOT / "harness" / "godot-harness-p2z17-house-proportion"
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
OUT = ROOT / "validation" / "godot" / "p2z17-m8-house-proportion"

KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
DEMO_BOX = (1035, 470, 1435, 705)
CROPS = {
    "south-row": (300, 385, 850, 510),
    "ne-row": (760, 215, 980, 340),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def scaled_box(box: tuple[int, int, int, int], w: int, h: int) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = box
    return (round(x0 * w / 1280), round(y0 * h / 720), round(x1 * w / 1280), round(y1 * h / 720))


def label(image: Image.Image, text: str) -> Image.Image:
    pad = 10
    title_h = 28
    canvas = Image.new("RGB", (image.width + pad * 2, image.height + title_h + pad * 2), (245, 241, 232))
    ImageDraw.Draw(canvas).text((pad, 8), text, fill=(45, 35, 28))
    canvas.paste(image, (pad, title_h + pad))
    return canvas


def resized_height(image: Image.Image, height: int) -> Image.Image:
    return image.resize((round(image.width * height / image.height), height), Image.Resampling.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, src: Path, note: str) -> None:
        files.append({
            "path": str(dst.relative_to(ROOT)).replace("\\", "/"),
            "source": str(src.relative_to(ROOT)).replace("\\", "/"),
            "bytes": dst.stat().st_size,
            "sha256": sha256(dst),
            "note": note,
        })

    for key in KEYS:
        name = f"m8-p2z17-proportion-{key}.png"
        src = P17 / "shots" / name
        dst = OUT / name
        shutil.copy2(src, dst)
        record(dst, src, f"Godot 4.8 p2z17 render: {key}")

    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    demo_zoom = demo.resize((demo.width * 3, demo.height * 3), Image.Resampling.LANCZOS)
    demo_path = OUT / "demo-village-core-3x.png"
    demo_zoom.save(demo_path)
    record(demo_path, DEMO, "demo visual target crop")

    p16_wide = Image.open(P16 / "shots" / "m8-p2z16-baseline-village-wide.png").convert("RGB")
    p17_wide = Image.open(P17 / "shots" / "m8-p2z17-proportion-village-wide.png").convert("RGB")
    panel_h = 430
    panels = [
        label(resized_height(demo_zoom, panel_h), "demo core"),
        label(resized_height(p16_wide, panel_h), "p2z16 baseline"),
        label(resized_height(p17_wide, panel_h), "p2z17 proportion pass"),
    ]
    sheet = Image.new("RGB", (sum(p.width for p in panels) + 32, max(p.height for p in panels) + 20), (226, 218, 205))
    x = 10
    for p in panels:
        sheet.paste(p, (x, 10))
        x += p.width + 12
    compare_path = OUT / "p2z17-demo-p2z16-p2z17-wide.png"
    sheet.save(compare_path)
    record(compare_path, P17 / "shots" / "m8-p2z17-proportion-village-wide.png", "three-panel wide comparison")

    p16_village = Image.open(P16 / "shots" / "m8-p2z16-baseline-village.png").convert("RGB")
    p17_village = Image.open(P17 / "shots" / "m8-p2z17-proportion-village.png").convert("RGB")
    for crop_name, box in CROPS.items():
        rows = []
        for tag, im in [("p2z16", p16_village), ("p2z17", p17_village)]:
            crop = im.crop(scaled_box(box, im.width, im.height))
            zoom = crop.resize((crop.width * 4, crop.height * 4), Image.Resampling.NEAREST)
            zoom_path = OUT / f"p2z17-{crop_name}-{tag}-4x.png"
            zoom.save(zoom_path)
            src = P16 / "shots" / "m8-p2z16-baseline-village.png" if tag == "p2z16" else P17 / "shots" / "m8-p2z17-proportion-village.png"
            record(zoom_path, src, f"{tag} {crop_name} 4x nearest crop")
            rows.append(label(zoom, f"{tag} / {crop_name}"))
        detail = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 12), (226, 218, 205))
        y = 0
        for row in rows:
            detail.paste(row, (0, y))
            y += row.height + 12
        detail_path = OUT / f"p2z17-vs-p2z16-{crop_name}.png"
        detail.save(detail_path)
        record(detail_path, P17 / "shots" / "m8-p2z17-proportion-village.png", "stacked p2z16/p2z17 detail comparison")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "layout_seed": 20261230,
        "camera_resolution": [1280, 720],
        "demo_box_1942x1214": list(DEMO_BOX),
        "crop_boxes_1280x720": {k: list(v) for k, v in CROPS.items()},
        "files": files,
    }
    manifest_path = OUT / "p2z17-evidence-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(files)} images and {manifest_path.name}")


if __name__ == "__main__":
    main()
