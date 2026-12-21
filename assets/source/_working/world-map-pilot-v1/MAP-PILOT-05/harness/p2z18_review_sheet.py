#!/usr/bin/env python3
"""Archive p2z18 attached-wing renders and p2z17/p2z18 comparisons."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
P17 = ROOT / "harness" / "godot-harness-p2z17-house-proportion"
P18 = ROOT / "harness" / "godot-harness-p2z18-attached-wing"
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
OUT = ROOT / "validation" / "godot" / "p2z18-m8-attached-wing"
KEYS = ["map-fit", "out-2x", "village", "village-wide", "field-upper", "river-bank"]
DEMO_BOX = (1035, 470, 1435, 705)
CROPS = {"south-row": (300, 385, 850, 520), "ne-row": (760, 215, 990, 345)}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def box_for(box: tuple[int, int, int, int], im: Image.Image) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = box
    return tuple(round(v * im.width / 1280) if i % 2 == 0 else round(v * im.height / 720) for i, v in enumerate((x0, y0, x1, y1)))  # type: ignore[return-value]


def label(im: Image.Image, text: str) -> Image.Image:
    canvas = Image.new("RGB", (im.width + 20, im.height + 48), (245, 241, 232))
    ImageDraw.Draw(canvas).text((10, 8), text, fill=(45, 35, 28))
    canvas.paste(im, (10, 38))
    return canvas


def fit_h(im: Image.Image, h: int) -> Image.Image:
    return im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, src: Path, note: str) -> None:
        files.append({"path": str(dst.relative_to(ROOT)).replace("\\", "/"), "source": str(src.relative_to(ROOT)).replace("\\", "/"), "bytes": dst.stat().st_size, "sha256": sha256(dst), "note": note})

    for key in KEYS:
        name = f"m8-p2z18-wing-{key}.png"
        src = P18 / "shots" / name
        dst = OUT / name
        shutil.copy2(src, dst)
        record(dst, src, f"Godot 4.8 p2z18 render: {key}")

    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    demo_zoom = demo.resize((demo.width * 3, demo.height * 3), Image.Resampling.LANCZOS)
    demo_path = OUT / "demo-village-core-3x.png"
    demo_zoom.save(demo_path)
    record(demo_path, DEMO, "demo visual target crop")

    p17_wide = Image.open(P17 / "shots" / "m8-p2z17-proportion-village-wide.png").convert("RGB")
    p18_wide = Image.open(P18 / "shots" / "m8-p2z18-wing-village-wide.png").convert("RGB")
    h = 430
    panels = [label(fit_h(demo_zoom, h), "demo core"), label(fit_h(p17_wide, h), "p2z17 proportion"), label(fit_h(p18_wide, h), "p2z18 attached wings")]
    sheet = Image.new("RGB", (sum(p.width for p in panels) + 32, max(p.height for p in panels) + 20), (226, 218, 205))
    x = 10
    for p in panels:
        sheet.paste(p, (x, 10))
        x += p.width + 12
    compare = OUT / "p2z18-demo-p2z17-p2z18-wide.png"
    sheet.save(compare)
    record(compare, P18 / "shots" / "m8-p2z18-wing-village-wide.png", "three-panel comparison")

    p17v = Image.open(P17 / "shots" / "m8-p2z17-proportion-village.png").convert("RGB")
    p18v = Image.open(P18 / "shots" / "m8-p2z18-wing-village.png").convert("RGB")
    diff_stats: dict[str, object] = {}
    for key in KEYS:
        a = Image.open(P17 / "shots" / f"m8-p2z17-proportion-{key}.png").convert("RGB")
        b = Image.open(P18 / "shots" / f"m8-p2z18-wing-{key}.png").convert("RGB")
        d = ImageChops.difference(a, b)
        changed = sum(1 for px in d.getdata() if px != (0, 0, 0))
        diff_stats[key] = {"changed_pixels": changed, "changed_ratio": round(changed / (a.width * a.height), 5), "bbox": list(d.getbbox()) if d.getbbox() else None}

    for crop_name, box in CROPS.items():
        rows = []
        for tag, im, src in [("p2z17", p17v, P17 / "shots" / "m8-p2z17-proportion-village.png"), ("p2z18", p18v, P18 / "shots" / "m8-p2z18-wing-village.png")]:
            crop = im.crop(box_for(box, im))
            zoom = crop.resize((crop.width * 4, crop.height * 4), Image.Resampling.NEAREST)
            zp = OUT / f"p2z18-{crop_name}-{tag}-4x.png"
            zoom.save(zp)
            record(zp, src, f"{tag} {crop_name} 4x crop")
            rows.append(label(zoom, f"{tag} / {crop_name}"))
        detail = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 12), (226, 218, 205))
        y = 0
        for row in rows:
            detail.paste(row, (0, y))
            y += row.height + 12
        dp = OUT / f"p2z18-vs-p2z17-{crop_name}.png"
        detail.save(dp)
        record(dp, P18 / "shots" / "m8-p2z18-wing-village.png", "stacked detail comparison")

    (OUT / "p2z18-pixel-diff.json").write_text(json.dumps(diff_stats, indent=2) + "\n", encoding="utf-8")
    manifest = {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "layout_seed": 20261230, "wing_rule": "variant % 5 in {1,3}, edge_len >= 30", "files": files}
    (OUT / "p2z18-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(diff_stats, indent=2))
    print(f"wrote {len(files)} images")


if __name__ == "__main__":
    main()
