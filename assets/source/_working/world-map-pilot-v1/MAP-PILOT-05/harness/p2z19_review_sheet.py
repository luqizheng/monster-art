#!/usr/bin/env python3
"""Archive p2z19 G0 hero-house candidates and build review sheets."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
DEMO_BOX = (1035, 470, 1435, 705)
OUT = ROOT / "validation" / "buildings-p2z19-g0-hero"
CANDIDATES = [
    ("hero-plaster-tile", 20261501),
    ("hero-stone-shingle", 20261502),
    ("hero-timber-thatch", 20261503),
    ("hero-plaster-tile-wing", 20261504),
]
STATUS = {
    "hero-plaster-tile": "FAIL: eye-level watercolor cottage, second house + scenery + ground, not 31deg bird's-eye",
    "hero-stone-shingle": "FAIL: eye-level illustration, twin gables + stone wall + road + trees, background not separable",
    "hero-timber-thatch": "FAIL: low-angle 2-storey house with balcony, trees and ground, not 31deg bird's-eye",
    "hero-plaster-tile-wing": "FAIL: eye-level thatched cottage in forest/grass, no clean neutral background, signature marks",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def label(im: Image.Image, text: str, size: int = 14) -> Image.Image:
    canvas = Image.new("RGB", (im.width, im.height + 46), (245, 241, 232))
    d = ImageDraw.Draw(canvas)
    y = 6
    for line in text.split("\n"):
        d.text((10, y), line, fill=(45, 35, 28))
        y += size + 3
    canvas.paste(im, (0, 44))
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, src: Path, note: str) -> None:
        files.append(
            {
                "path": dst.relative_to(ROOT).as_posix(),
                "source": src.relative_to(ROOT).as_posix(),
                "bytes": dst.stat().st_size,
                "sha256": sha256(dst),
                "note": note,
            }
        )

    thumbs: list[tuple[str, Image.Image]] = []
    for slug, seed in CANDIDATES:
        src = ROOT / "outputs" / f"house-{slug}-p2z19-{seed}-1024.png"
        dst = OUT / src.name
        shutil.copy2(src, dst)
        record(dst, src, f"p2z19 G0 candidate {slug} seed {seed}")
        im = Image.open(src).convert("RGB")
        thumbs.append((slug, im))

    cell = 512
    pad = 14
    sheet = Image.new("RGB", (cell * 2 + pad * 3, (cell + 76) * 2 + pad * 3), (226, 218, 205))
    for idx, (slug, im) in enumerate(thumbs):
        t = im.resize((cell, cell), Image.Resampling.LANCZOS)
        t = label(t, f"p2z19 {slug}\n{STATUS[slug][:62]}")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 76 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z19-hero-candidates-contact.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of p2z19 candidates")

    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    demo_t = demo.resize((340, round(demo.height * 340 / demo.width)), Image.Resampling.LANCZOS)
    panels = [label(demo_t, "demo target (core crop)")]
    for slug, im in thumbs:
        panels.append(label(im.resize((340, 340), Image.Resampling.LANCZOS), f"p2z19 {slug}"))
    width = sum(p.width for p in panels) + 10 * (len(panels) + 1)
    height = max(p.height for p in panels) + 20
    row = Image.new("RGB", (width, height), (226, 218, 205))
    x = 10
    for p in panels:
        row.paste(p, (x, 10))
        x += p.width + 10
    compare = OUT / "p2z19-demo-vs-candidates.png"
    row.save(compare)
    record(compare, contact, "demo reference next to four p2z19 candidates")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO",
        "prompt_version": "0.1.0",
        "verdict": "G0 FAIL (0/4 pass)",
        "files": files,
    }
    (OUT / "p2z19-evidence-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()