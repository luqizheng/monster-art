#!/usr/bin/env python3
"""Archive p2z26 reference-guided (image_edit / Seedream 5.5) hero-house repaint candidates."""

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
OUT = ROOT / "validation" / "buildings-p2z26-hero-repaint"

CANDIDATES = [
    ("plaster-tile", "20262601", "https://aka.doubaocdn.com/s/wem4oCehIG"),
    ("stone-shingle", "20262602", "https://aka.doubaocdn.com/s/l2wMqCqaJS"),
    ("timber-thatch", "20262603", "https://aka.doubaocdn.com/s/U1LgeKuPle"),
    ("plaster-tile-wing", "20262604", "https://aka.doubaocdn.com/s/zkgVZoUgBW"),
]
STATUS = {
    "plaster-tile": "PASS handpaint (tiles/plaster/timber/stone). Drift: larger in frame, stronger timber framing on gable",
    "stone-shingle": "PASS handpaint (shingle courses/stone walls). Drift: wall turns fully stone with corner quoins; chimney simplified",
    "timber-thatch": "PASS handpaint (straw strokes/thatch eave). Drift: larger in frame, gable timber frame added",
    "plaster-tile-wing": "PASS handpaint (tiles/plaster/annex). Drift: larger in frame, annex narrower, gable timber frame added",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def label(im: Image.Image, text: str, size: int = 14) -> Image.Image:
    canvas = Image.new("RGB", (im.width, im.height + 44), (245, 241, 232))
    d = ImageDraw.Draw(canvas)
    y = 6
    for line in text.split("\n"):
        d.text((10, y), line, fill=(45, 35, 28))
        y += size + 3
    canvas.paste(im, (0, 42))
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, src: Path, note: str) -> None:
        files.append(
            {
                "path": dst.relative_to(ROOT).as_posix(),
                "source": src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else str(src),
                "bytes": dst.stat().st_size,
                "sha256": sha256(dst),
                "note": note,
            }
        )

    # style reference crop derived deterministically from demo
    demo_full = Image.open(DEMO).convert("RGB")
    style_crop = demo_full.crop(DEMO_BOX)
    style_ref = style_crop.resize((1200, 705), Image.Resampling.LANCZOS)
    style_ref_path = OUT / "p2z26-demo-style-ref-3x.png"
    style_ref.save(style_ref_path)
    record(style_ref_path, style_ref_path, "demo style crop (1035,470,1435,705) upscaled 3x, passed as image 2 to image_edit")

    base_imgs: list[tuple[str, Image.Image]] = []
    cand_imgs: list[tuple[str, Image.Image]] = []
    records: list[dict[str, object]] = []
    for slug, seed_probe, uri in CANDIDATES:
        base_src = HARNESS / f"hero-base-{slug}.png"
        base_dst = OUT / f"p2z26-base-{slug}.png"
        shutil.copy2(base_src, base_dst)
        record(base_dst, base_src, f"p2z24 Godot 40deg base blockout {slug}")

        cand_src = ROOT / "outputs" / f"house-repaint-{slug}-p2z26-s5.5-1536.png"
        cand_dst = OUT / cand_src.name
        shutil.copy2(cand_src, cand_dst)
        record(cand_dst, cand_src, f"p2z26 image_edit (seedream_5.5) candidate {slug}")
        bim = Image.open(base_src).convert("RGB")
        cim = Image.open(cand_src).convert("RGB")
        base_imgs.append((slug, bim))
        cand_imgs.append((slug, cim))
        records.append(
            {
                "variant": f"repaint-{slug}",
                "slug": slug,
                "canonical_output": f"outputs/{cand_src.name}",
                "output_size": list(cim.size),
                "size_bytes": cand_dst.stat().st_size,
                "sha256": sha256(cand_dst),
                "prompt_id_ref": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
                "prompt_version": "0.3.0",
                "tool": "image_edit (multi-image reference edit)",
                "model_version": "seedream_5.5",
                "seed": None,
                "seed_note": "tool does not expose a seed parameter",
                "requested_size": [1024, 1024],
                "loras": [],
                "controlnet": None,
                "style_reference": {
                    "source": "reference/demo/demo-handpainted-river-village.png",
                    "crop_box": list(DEMO_BOX),
                    "resized": [1200, 705],
                    "archive_copy": "validation/buildings-p2z26-hero-repaint/p2z26-demo-style-ref-3x.png",
                    "sha256": sha256(style_ref_path),
                },
                "init_image": {
                    "local_path": base_src.relative_to(ROOT).as_posix(),
                    "sha256": sha256(base_src),
                },
                "source_uri": uri,
                "status": "CANDIDATE_UNREVIEWED",
            }
        )

    # 2x2 contact sheet
    cell = 512
    pad = 14
    sheet = Image.new("RGB", (cell * 2 + pad * 3, (cell + 74) * 2 + pad * 3), (226, 218, 205))
    for idx, (slug, cim) in enumerate(cand_imgs):
        t = label(cim.resize((cell, cell), Image.Resampling.LANCZOS), f"p2z26 {slug}  (image_edit seedream_5.5)")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 74 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z26-repaint-contact.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of p2z26 candidates")

    # comparison grid: demo + base + repaint per variant (3 cols x 4 rows)
    pw = 380
    demo = demo_full.crop(DEMO_BOX)
    demo_t = demo.resize((pw, round(demo.height * pw / demo.width)), Image.Resampling.LANCZOS)
    rows = []
    for (slug, bim), (_, cim) in zip(base_imgs, cand_imgs):
        rows.append(
            [
                label(demo_t, "demo target (core crop)"),
                label(bim.resize((pw, pw), Image.Resampling.LANCZOS), f"base {slug} (Godot 40deg)"),
                label(cim.resize((pw, pw), Image.Resampling.LANCZOS), f"p2z26 repaint {slug} (v0.3.0)"),
            ]
        )
    row_w = sum(p.width for p in rows[0]) + 10 * (len(rows[0]) + 1)
    row_h = max(p.height for p in rows[0])
    compare = Image.new("RGB", (row_w, row_h * len(rows) + 10 * (len(rows) + 1)), (226, 218, 205))
    for r, row in enumerate(rows):
        x = 10
        for p in row:
            compare.paste(p, (x, 10 + r * (row_h + 10)))
            x += p.width + 10
    cmp_path = OUT / "p2z26-demo-base-repaint.png"
    compare.save(cmp_path)
    record(cmp_path, cmp_path, "demo crop vs 40deg base vs p2z26 repaint for each variant")

    gen = {
        "schema": "map-pilot-05-p2z26-hero-repaint-generation-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "CANDIDATE_UNREVIEWED",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.3.0",
        "tool": "image_edit (multi-image reference edit)",
        "model_version": "seedream_5.5",
        "records": records,
    }
    gen_path = ROOT / "outputs" / "generation-records-hero-repaint-p2z26.json"
    gen_path.write_text(json.dumps(gen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    record(gen_path, gen_path, "p2z26 generation record")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.3.0",
        "tool": "image_edit",
        "model_version": "seedream_5.5",
        "base_harness": "godot-harness-p2z24-hero-tilt40",
        "building_tilt_from_vertical_deg": 40.0,
        "verdict": "G0 CONDITIONAL PASS on hand-painted material (4/4 show demo-level brushwork); geometry/scale drift noted (larger in frame, added timber framing / stone cladding details) - human art review still required",
        "candidate_status": {slug: STATUS[slug] for slug, _, _ in CANDIDATES},
        "files": files,
    }
    (OUT / "p2z26-evidence-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()