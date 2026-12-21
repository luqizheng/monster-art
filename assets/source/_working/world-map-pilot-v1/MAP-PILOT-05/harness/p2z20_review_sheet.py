#!/usr/bin/env python3
"""Archive p2z20 controlled-repaint candidates, base blockouts and exploration probes."""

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
HARNESS = ROOT / "harness" / "godot-harness-p2z20-hero-base" / "shots"
OUT = ROOT / "validation" / "buildings-p2z20-hero-repaint"
EXPLORE = OUT / "exploration"

CANDIDATES = [
    ("plaster-tile", 20262001, "0.62"),
    ("stone-shingle", 20262002, "0.62"),
    ("timber-thatch", 20262003, "0.62"),
    ("plaster-tile-wing", 20262004, "0.62"),
]
STATUS = {
    "plaster-tile": "PASS view/outline; weak handpaint: flat red roof + flat plaster",
    "stone-shingle": "PASS view; roof plane flat, walls smooth blockout, arch-like openings",
    "timber-thatch": "PASS view; over-smoothed low-poly look, thatch has no straw strokes",
    "plaster-tile-wing": "PASS view + wing outline; stone side wall ok, rest flat",
}

EXPLORATION = [
    ("house-repaint-test-tile-d80-s80-1024.png", "tile CN s0.80 + denoise 0.80", 20262101,
     "818a971d-7b8a-4400-a293-424260262f3f", "roof bands appear, still flat shading; not handpainted"),
    ("house-repaint-test-tile-d90-s70-1024.png", "tile CN s0.70 + denoise 0.90", 20262102,
     "2e82070a-60f6-4c0b-a0ae-26ee06031c0a", "same as d80/s80 with cleaner edges; still flat shading"),
    ("house-repaint-test-wc60-d72-t75-1024.png", "watercolor LoRA 0.60 + tile CN s0.75 + denoise 0.72", 20262201,
     "e75337f4-07f3-4523-babc-de989ea97929", "LoRA has almost no visible effect under tile lock; flat shading"),
    ("house-repaint-test-wc75-d85-t70-1024.png", "watercolor LoRA 0.75 + tile CN s0.70 + denoise 0.85", 20262202,
     "fe10a1ed-756e-46ff-aea7-1c2f14ecd209", "LoRA still weak; structure held, flat shading"),
    ("house-repaint-test-d80-1024.png", "no CN, denoise 0.80", 20262301,
     "3c51d8f6-e211-4e1e-b7f1-1a172d6be854", "structure drifts (tile ridge strip, new porch, window count); clay/3D look"),
    ("house-repaint-test-d88-1024.png", "no CN, denoise 0.88", 20262302,
     "f5796e7e-82f1-4210-865c-d454e2cce9a7", "view drifts to lower angle; 5 arch windows replace door; smooth 3D render"),
]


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
    EXPLORE.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []
    exploration: list[dict[str, object]] = []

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

    # 1. base blockouts (Godot renders) + candidates (ComfyUI outputs)
    base_imgs: list[tuple[str, Image.Image]] = []
    cand_imgs: list[tuple[str, Image.Image]] = []
    for slug, seed, denoise in CANDIDATES:
        base_src = HARNESS / f"hero-base-{slug}.png"
        base_dst = OUT / base_src.name
        shutil.copy2(base_src, base_dst)
        record(base_dst, base_src, f"p2z20 Godot 31deg base blockout {slug}")
        base_imgs.append((slug, Image.open(base_src).convert("RGB")))

        cand_src = ROOT / "outputs" / f"house-repaint-{slug}-p2z20-{seed}-1024.png"
        cand_dst = OUT / cand_src.name
        shutil.copy2(cand_src, cand_dst)
        record(cand_dst, cand_src, f"p2z20 repaint candidate {slug} seed {seed} denoise {denoise}")
        cand_imgs.append((slug, Image.open(cand_src).convert("RGB")))

    # 2. contact sheet 2x2 of candidates
    cell = 512
    pad = 14
    sheet = Image.new("RGB", (cell * 2 + pad * 3, (cell + 76) * 2 + pad * 3), (226, 218, 205))
    for idx, (slug, im) in enumerate(cand_imgs):
        t = im.resize((cell, cell), Image.Resampling.LANCZOS)
        t = label(t, f"p2z20 {slug}\n{STATUS[slug][:62]}")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 76 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z20-repaint-candidates-contact.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of p2z20 candidates")

    # 3. demo vs base vs repaint grid: 5 columns x 2 rows
    demo = Image.open(DEMO).convert("RGB").crop(DEMO_BOX)
    pw = 340
    demo_t = demo.resize((pw, round(demo.height * pw / demo.width)), Image.Resampling.LANCZOS)
    demo_panel = label(demo_t, "demo target (core crop)")
    top: list[Image.Image] = [demo_panel]
    bottom: list[Image.Image] = [label(demo_t, "demo target (core crop)")]
    for (slug, bim), (_, cim) in zip(base_imgs, cand_imgs):
        top.append(label(bim.resize((pw, pw), Image.Resampling.LANCZOS), f"base {slug}\n(Godot 31deg blockout)"))
        bottom.append(label(cim.resize((pw, pw), Image.Resampling.LANCZOS), f"p2z20 repaint {slug}\ndenoise 0.62"))
    rows = [top, bottom]
    row_w = sum(p.width for p in top) + 10 * (len(top) + 1)
    row_h = max(p.height for p in top)
    grid = Image.new("RGB", (row_w, row_h * 2 + 30), (226, 218, 205))
    for r, row in enumerate(rows):
        x = 10
        for p in row:
            grid.paste(p, (x, 10 + r * (row_h + 10)))
            x += p.width + 10
    compare = OUT / "p2z20-demo-base-repaint.png"
    grid.save(compare)
    record(compare, contact, "demo reference + base blockouts + p2z20 repaint candidates")

    # 4. exploration probes: move out of outputs/ into validation/exploration
    ex_imgs: list[tuple[str, Image.Image]] = []
    for fname, params, seed, pid, note in EXPLORATION:
        src = ROOT / "outputs" / fname
        if not src.exists():
            raise FileNotFoundError(src)
        dst = EXPLORE / fname
        shutil.move(str(src), str(dst))
        exploration.append(
            {
                "path": dst.relative_to(ROOT).as_posix(),
                "bytes": dst.stat().st_size,
                "sha256": sha256(dst),
                "base": "p2z20-base-plaster-tile.png",
                "params": params,
                "seed": seed,
                "server_prompt_id": pid,
                "observation": note,
            }
        )
        ex_imgs.append((params, Image.open(dst).convert("RGB")))

    ecell = 340
    esheet = Image.new("RGB", (ecell * 3 + pad * 4, (ecell + 60) * 2 + pad * 3), (226, 218, 205))
    for idx, (params, im) in enumerate(ex_imgs):
        t = label(im.resize((ecell, ecell), Image.Resampling.LANCZOS), params[:52])
        x = pad + (idx % 3) * (ecell + pad)
        y = pad + (idx // 3) * (ecell + 60 + pad)
        esheet.paste(t, (x, y))
    econtact = OUT / "p2z20-exploration-contact.png"
    esheet.save(econtact)
    record(econtact, econtact, "3x2 contact sheet of p2z20 parameter exploration (base plaster-tile)")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.1.0",
        "verdict": "G0 FAIL (0/4 pass): view/outline/background PASS, hand-painted material FAIL",
        "files": files,
        "exploration": exploration,
    }
    (OUT / "p2z20-evidence-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(files)} files + {len(exploration)} exploration probes -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()