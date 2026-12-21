#!/usr/bin/env python3
"""Archive p2z21-p2z24 G0 hero-house proportion / tilt probes (40deg building tilt)."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"
DEMO_BOX = (1035, 470, 1435, 705)
HARNESS = ROOT / "harness"
OUT = ROOT / "validation" / "buildings-p2z24-hero-tilt40"
ARCHIVE = OUT / "probes"

SLUGS = ["plaster-tile", "stone-shingle", "timber-thatch", "plaster-tile-wing"]
BG = (128, 128, 128)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def label(im: Image.Image, text: str, size: int = 13, bottom: int = 46) -> Image.Image:
    canvas = Image.new("RGB", (im.width, im.height + bottom), (245, 241, 232))
    d = ImageDraw.Draw(canvas)
    y = 5
    for line in text.split("\n"):
        d.text((8, y), line, fill=(45, 35, 28))
        y += size + 3
    canvas.paste(im, (0, bottom))
    return canvas


def bbox_of(im: Image.Image) -> tuple[int, int, int, int]:
    """Bounding box of non-background pixels (background is uniform mid-gray)."""
    rgb = im.convert("RGB")
    bg = Image.new("RGB", rgb.size, BG)
    diff = ImageChops.difference(rgb, bg).convert("L")
    mask = diff.point(lambda v: 255 if v > 16 else 0)
    return mask.getbbox() or (0, 0, rgb.width, rgb.height)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, src: Path, note: str, **extra: object) -> None:
        entry: dict[str, object] = {
            "path": dst.relative_to(ROOT).as_posix(),
            "source": src.relative_to(ROOT).as_posix(),
            "bytes": dst.stat().st_size,
            "sha256": sha256(dst),
            "note": note,
        }
        entry.update(extra)
        files.append(entry)

    # 1. copy outputs of p2z21-p2z24 harnesses into archive/probes/
    shots: dict[str, dict[str, Path]] = {}
    for name in [
        "godot-harness-p2z21-hero-proportion",
        "godot-harness-p2z22-hero-proportion",
        "godot-harness-p2z23-tilt-test",
        "godot-harness-p2z24-hero-tilt40",
    ]:
        tag = name.split("-")[2]  # p2z21 ... p2z24
        src_dir = HARNESS / name / "shots"
        shots[tag] = {}
        for png in sorted(src_dir.glob("*.png")):
            dst = ARCHIVE / f"{tag}-{png.name}"
            shutil.copy2(png, dst)
            record(dst, png, f"{tag} Godot render ({png.name})")
            shots[tag][png.name] = png

    # 2. p2z24 2x2 contact sheet
    cell = 512
    pad = 14
    sheet = Image.new("RGB", (cell * 2 + pad * 3, (cell + 46) * 2 + pad * 3), (226, 218, 205))
    for idx, slug in enumerate(SLUGS):
        im = Image.open(shots["p2z24"][f"hero-base-{slug}.png"]).convert("RGB")
        t = label(im.resize((cell, cell), Image.Resampling.LANCZOS), f"p2z24 {slug}  TILT 40deg  HERO_SCALE 14.4")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 46 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z24-tilt40-bases-2x2.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of the four p2z24 40deg base blockouts")

    # 3. tilt comparison: demo crop + 31 / 40 / 47 columns for plaster-tile and wing rows
    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    col = 300
    demo_t = demo.resize((col, round(demo.height * col / demo.width)), Image.Resampling.LANCZOS)
    rows = []
    for slug in ["plaster-tile", "plaster-tile-wing"]:
        row = [label(demo_t, "demo target (core crop)")]
        for tilt in (31, 40, 47):
            src = shots["p2z23"][f"hero-base-{slug}-t{tilt}.png"]
            im = Image.open(src).convert("RGB")
            x0, y0, x1, y1 = bbox_of(im)
            bw, bh = x1 - x0, y1 - y0
            row.append(
                label(
                    im.resize((col, col), Image.Resampling.LANCZOS),
                    f"{slug}  tilt {tilt}deg\nbbox {bw}x{bh}  W/H {bw / bh:.2f}",
                )
            )
        rows.append(row)
    row_w = sum(p.width for p in rows[0]) + 10 * (len(rows[0]) + 1)
    row_h = max(p.height for p in rows[0])
    grid = Image.new("RGB", (row_w, row_h * len(rows) + 10 * (len(rows) + 1)), (226, 218, 205))
    for r, row in enumerate(rows):
        x = 10
        for p in row:
            grid.paste(p, (x, 10 + r * (row_h + 10)))
            x += p.width + 10
    tilt_cmp = OUT / "p2z24-tilt-compare-31-40-47.png"
    grid.save(tilt_cmp)
    record(tilt_cmp, tilt_cmp, "p2z23 tilt comparison (31/40/47deg) vs demo crop, p2z24 body and wing")

    # 4. progression: demo crop + p2z21 + p2z22 + p2z23@40 + p2z24 (two rows)
    pw = 300
    rows = []
    for slug in ["plaster-tile", "plaster-tile-wing"]:
        row = [label(demo_t, "demo target (core crop)")]
        row.append(label(Image.open(shots["p2z21"][f"hero-base-{slug}.png"]).convert("RGB").resize((pw, pw), Image.Resampling.LANCZOS), "p2z21  tilt 31deg\nwall 19 / roof 20"))
        row.append(label(Image.open(shots["p2z22"][f"hero-base-{slug}.png"]).convert("RGB").resize((pw, pw), Image.Resampling.LANCZOS), "p2z22  tilt 31deg\nwall 26 / roof 26"))
        row.append(label(Image.open(shots["p2z23"][f"hero-base-{slug}-t40.png"]).convert("RGB").resize((pw, pw), Image.Resampling.LANCZOS), "p2z23  tilt 40deg\nscale 11.0"))
        row.append(label(Image.open(shots["p2z24"][f"hero-base-{slug}.png"]).convert("RGB").resize((pw, pw), Image.Resampling.LANCZOS), "p2z24  tilt 40deg\nscale 14.4 (final base)"))
        rows.append(row)
    row_w = sum(p.width for p in rows[0]) + 10 * (len(rows[0]) + 1)
    row_h = max(p.height for p in rows[0])
    grid = Image.new("RGB", (row_w, row_h * len(rows) + 10 * (len(rows) + 1)), (226, 218, 205))
    for r, row in enumerate(rows):
        x = 10
        for p in row:
            grid.paste(p, (x, 10 + r * (row_h + 10)))
            x += p.width + 10
    prog = OUT / "p2z24-progression-vs-demo.png"
    grid.save(prog)
    record(prog, prog, "progression sheet p2z21 -> p2z22 -> p2z23(40deg) -> p2z24(40deg) vs demo crop")

    # 5. harness script snapshots
    for name in ["godot-harness-p2z22-hero-proportion", "godot-harness-p2z24-hero-tilt40"]:
        src = HARNESS / name / "main.gd"
        dst = ARCHIVE / f"{name.split('-')[2]}-main.gd.txt"
        shutil.copy2(src, dst)
        record(dst, src, f"{name} script snapshot")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "stage": "G0 hero-house base blockouts (proportion correction -> building tilt 40deg)",
        "status": "CANDIDATE (base blockout); visual/top-down tilt decision CONFIRMED by user 2026-12-21",
        "decision": {
            "building_tilt_from_vertical_deg": 40.0,
            "ground_y": 0.766044443118978,
            "height_y": 0.6427876096865393,
            "vegetation_tilt_from_vertical_deg": 31.0,
            "vegetation_tilt_status": "OPEN (whether to unify at 40deg)",
            "decided_by": "user",
            "decided_at": "2026-12-21",
        },
        "p2z24_params": {
            "size": [34.0, 24.0],
            "yaw_rad": 0.45,
            "wall_h": 26.0,
            "roof_h": 26.0,
            "eave": 1.5,
            "hero_scale": 14.4,
            "root_px": [512.0, 668.0],
            "canvas": [1024, 1024],
            "background_gray": 0.5,
            "outputs": SLUGS,
        },
        "probes": {
            "p2z21": "godot-harness-p2z21-hero-proportion (tilt 31, wall 19, roof 20, 38x26, yaw 0.22, scale 17, root 512,560)",
            "p2z22": "godot-harness-p2z22-hero-proportion (tilt 31, wall 26, roof 26, 34x24, yaw 0.45, scale 14.5, root 512,545; back-slope & gable geometry fixes)",
            "p2z23": "godot-harness-p2z23-tilt-test (same house rendered at 31/40/47deg, scale 11.0, root 512,515)",
            "p2z24": "godot-harness-p2z24-hero-tilt40 (tilt 40, same proportions as p2z22, scale 14.4, root 512,668)",
        },
        "verdict": "G0 base blockout PASS for view/proportion framing; handpainted material still pending (not repainted at 40deg yet)",
        "files": files,
    }
    mpath = OUT / "p2z24-evidence-manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()