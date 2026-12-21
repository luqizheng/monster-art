#!/usr/bin/env python3
"""Archive p2z25 40deg controlled-repaint candidates, base blockouts and probes."""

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
HARNESS = ROOT / "harness" / "godot-harness-p2z24-hero-tilt40" / "shots"
OUT = ROOT / "validation" / "buildings-p2z25-hero-repaint"
EXPLORE = OUT / "exploration"

CANDIDATES = [
    ("plaster-tile", 20262501, "0.62"),
    ("stone-shingle", 20262502, "0.62"),
    ("timber-thatch", 20262503, "0.62"),
    ("plaster-tile-wing", 20262504, "0.62"),
]
STATUS = {
    "plaster-tile": "FAIL handpaint: red roof flat, wobbly eave/ridge, walls flat plaster",
    "stone-shingle": "FAIL handpaint + drift: roof reads as flat brown mass, arch door replaces plank door, door/window layout changed",
    "timber-thatch": "FAIL handpaint: thatch is smooth flat tan, walls flat, ridge deformed",
    "plaster-tile-wing": "FAIL handpaint + drift: annex shrinks and roof bands are flat, side wall/yellow wood and loose stone block appear",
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

    base_imgs: list[tuple[str, Image.Image]] = []
    cand_imgs: list[tuple[str, Image.Image]] = []
    for slug, seed, denoise in CANDIDATES:
        base_src = HARNESS / f"hero-base-{slug}.png"
        base_dst = OUT / f"p2z25-base-{slug}.png"
        shutil.copy2(base_src, base_dst)
        record(base_dst, base_src, f"p2z24 Godot 40deg base blockout {slug}")

        cand_src = ROOT / "outputs" / f"house-repaint-{slug}-p2z25-{seed}-1024.png"
        cand_dst = OUT / cand_src.name
        shutil.copy2(cand_src, cand_dst)
        record(cand_dst, cand_src, f"p2z25 repaint candidate {slug} seed {seed} denoise {denoise}")
        base_imgs.append((slug, Image.open(base_src).convert("RGB")))
        cand_imgs.append((slug, Image.open(cand_src).convert("RGB")))

    # contact 2x2
    cell = 512
    pad = 14
    sheet = Image.new("RGB", (cell * 2 + pad * 3, (cell + 76) * 2 + pad * 3), (226, 218, 205))
    for idx, (slug, im) in enumerate(cand_imgs):
        t = im.resize((cell, cell), Image.Resampling.LANCZOS)
        t = label(t, f"p2z25 {slug}\n{STATUS[slug][:62]}")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 76 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z25-repaint-contact.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of p2z25 candidates")

    # demo vs base vs repaint grid (5 cols x 2 rows)
    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    pw = 340
    demo_t = demo.resize((pw, round(demo.height * pw / demo.width)), Image.Resampling.LANCZOS)
    demo_panel = label(demo_t, "demo target (core crop)")
    top: list[Image.Image] = [demo_panel]
    bottom: list[Image.Image] = [label(demo_t, "demo target (core crop)")]
    for (slug, bim), (_, cim) in zip(base_imgs, cand_imgs):
        top.append(label(bim.resize((pw, pw), Image.Resampling.LANCZOS), f"base {slug}\n(Godot 40deg blockout)"))
        bottom.append(label(cim.resize((pw, pw), Image.Resampling.LANCZOS), f"p2z25 repaint {slug}\ndenoise 0.62"))
    rows = [top, bottom]
    row_w = sum(p.width for p in top) + 10 * (len(top) + 1)
    row_h = max(p.height for p in top)
    grid = Image.new("RGB", (row_w, row_h * 2 + 30), (226, 218, 205))
    for r, row in enumerate(rows):
        x = 10
        for p in row:
            grid.paste(p, (x, 10 + r * (row_h + 10)))
            x += p.width + 10
    compare = OUT / "p2z25-demo-base-repaint.png"
    grid.save(compare)
    record(compare, contact, "demo reference + 40deg base blockouts + p2z25 repaint candidates")

    # exploration probes contact
    ex_dir = EXPLORE
    ex_files = sorted(ex_dir.glob("house-repaint-explore-*.png")) if ex_dir.exists() else []
    ex_imgs: list[tuple[str, Image.Image]] = []
    for src in ex_files:
        dst = src  # already in archive folder
        record(dst, dst, f"p2z25 exploration probe {src.name}")
        ex_imgs.append((src.stem, Image.open(src).convert("RGB")))
    if ex_imgs:
        ecell = 440
        esheet = Image.new("RGB", (ecell * len(ex_imgs) + pad * (len(ex_imgs) + 1), ecell + 76 + pad * 2), (226, 218, 205))
        for idx, (name, im) in enumerate(ex_imgs):
            t = label(im.resize((ecell, ecell), Image.Resampling.LANCZOS), name[:58])
            esheet.paste(t, (pad + idx * (ecell + pad), pad))
        econtact = OUT / "p2z25-exploration-contact.png"
        esheet.save(econtact)
        record(econtact, econtact, "p2z25 parameter exploration contact sheet (base plaster-tile 40deg)")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.2.0",
        "base_harness": "godot-harness-p2z24-hero-tilt40",
        "building_tilt_from_vertical_deg": 40.0,
        "verdict": "G0 FAIL (0/4 pass): 40deg view/outline mostly retained, hand-painted material still FAIL; 2 of 4 show geometry drift",
        "files": files,
    }
    (OUT / "p2z25-evidence-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()