#!/usr/bin/env python3
"""Archive p2z27 framing-locked reference-guided hero-house repaint candidates (prompt v0.4.0)."""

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
HARNESS = ROOT / "harness" / "godot-harness-p2z24-hero-tilt40" / "shots"
OUT = ROOT / "validation" / "buildings-p2z27-hero-repaint"
STYLE_REF_SRC = ROOT / "validation" / "buildings-p2z26-hero-repaint" / "p2z26-demo-style-ref-3x.png"

CANDIDATES = [
    ("plaster-tile", "https://aka.doubaocdn.com/s/wCJF9pcp5U"),
    ("stone-shingle", "https://aka.doubaocdn.com/s/WlhtPdG1hi"),
    ("timber-thatch", "https://aka.doubaocdn.com/s/3fyBb4ceHL"),
    ("plaster-tile-wing", "https://aka.doubaocdn.com/s/41lsGduVeR"),
]
REJECTED = [
    {
        "variant": "repaint-stone-shingle",
        "slug": "stone-shingle",
        "source_uri": "https://aka.doubaocdn.com/s/Zcd8of5qMN",
        "reason": "background corner pixel (163,161,158), not flat mid-grey (127,127,127); rejected and regenerated",
    }
]
STATUS = {
    "plaster-tile": "PASS handpaint + framing close to base (bbox W 0.73 vs 0.64 because of wobbly eave/shadow; gable timber reduced to thin edge beam)",
    "stone-shingle": "PASS handpaint; plaster walls kept, stone base only; shadow watercolor reaches near right edge (bbox right=1532/1536)",
    "timber-thatch": "PASS handpaint; only thin beam along gable edge, straw eave wider than base eave",
    "plaster-tile-wing": "PASS handpaint; annex closer to base width but still slightly narrower; gable timber reduced",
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


def content_bbox(im: Image.Image, bg: int = 127) -> tuple[int, int, int, int]:
    diff = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, (bg, bg, bg))).convert("L")
    return diff.point(lambda v: 255 if v > 18 else 0).getbbox() or (0, 0, im.width, im.height)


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

    style_ref = OUT / "p2z27-demo-style-ref-3x.png"
    shutil.copy2(STYLE_REF_SRC, style_ref)
    record(style_ref, STYLE_REF_SRC, "demo style crop 3x, same bytes as p2z26 image 2")

    base_imgs: list[tuple[str, Image.Image]] = []
    cand_imgs: list[tuple[str, Image.Image]] = []
    prev_imgs: list[tuple[str, Image.Image]] = []
    records: list[dict[str, object]] = []
    metrics: dict[str, dict[str, object]] = {}
    for slug, uri in CANDIDATES:
        base_src = HARNESS / f"hero-base-{slug}.png"
        base_dst = OUT / f"p2z27-base-{slug}.png"
        shutil.copy2(base_src, base_dst)
        record(base_dst, base_src, f"p2z24 Godot 40deg base blockout {slug}")

        cand_src = ROOT / "outputs" / f"house-repaint-{slug}-p2z27-s5.5-1536.png"
        cand_dst = OUT / cand_src.name
        shutil.copy2(cand_src, cand_dst)
        record(cand_dst, cand_src, f"p2z27 image_edit (seedream_5.5) candidate {slug}")
        prev_src = ROOT / "validation" / "buildings-p2z26-hero-repaint" / f"house-repaint-{slug}-p2z26-s5.5-1536.png"
        bim = Image.open(base_src).convert("RGB")
        cim = Image.open(cand_src).convert("RGB")
        pim = Image.open(prev_src).convert("RGB")
        base_imgs.append((slug, bim))
        cand_imgs.append((slug, cim))
        prev_imgs.append((slug, pim))
        bbb = content_bbox(bim)
        cbb = content_bbox(cim)
        metrics[slug] = {
            "base_bbox_frac": [round((bbb[2] - bbb[0]) / bim.width, 3), round((bbb[3] - bbb[1]) / bim.height, 3)],
            "p2z27_bbox_frac": [round((cbb[2] - cbb[0]) / cim.width, 3), round((cbb[3] - cbb[1]) / cim.height, 3)],
            "p2z27_corner_pixel": list(cim.getpixel((5, 5))),
        }
        records.append(
            {
                "variant": f"repaint-{slug}",
                "slug": slug,
                "canonical_output": f"outputs/{cand_src.name}",
                "output_size": list(cim.size),
                "size_bytes": cand_dst.stat().st_size,
                "sha256": sha256(cand_dst),
                "prompt_id_ref": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
                "prompt_version": "0.4.0",
                "tool": "image_edit (multi-image reference edit)",
                "model_version": "seedream_5.5",
                "seed": None,
                "seed_note": "tool does not expose a seed parameter",
                "requested_size": [1024, 1024],
                "loras": [],
                "controlnet": None,
                "style_reference": {
                    "source": "validation/buildings-p2z26-hero-repaint/p2z26-demo-style-ref-3x.png",
                    "derived_from": "reference/demo/demo-handpainted-river-village.png",
                    "crop_box": list(DEMO_BOX),
                    "resized": [1200, 705],
                    "archive_copy": "validation/buildings-p2z27-hero-repaint/p2z27-demo-style-ref-3x.png",
                    "sha256": sha256(style_ref),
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
        t = label(cim.resize((cell, cell), Image.Resampling.LANCZOS), f"p2z27 {slug}  (image_edit seedream_5.5, v0.4.0)")
        x = pad + (idx % 2) * (cell + pad)
        y = pad + (idx // 2) * (cell + 74 + pad)
        sheet.paste(t, (x, y))
    contact = OUT / "p2z27-repaint-contact.png"
    sheet.save(contact)
    record(contact, contact, "2x2 contact sheet of p2z27 candidates")

    # comparison grid: base + p2z26 + p2z27 per variant (3 cols x 4 rows)
    pw = 380
    rows = []
    for (slug, bim), (_, pim), (_, cim) in zip(base_imgs, prev_imgs, cand_imgs):
        rows.append(
            [
                label(bim.resize((pw, pw), Image.Resampling.LANCZOS), f"base {slug} (Godot 40deg)"),
                label(pim.resize((pw, pw), Image.Resampling.LANCZOS), f"p2z26 repaint {slug} (v0.3.0)"),
                label(cim.resize((pw, pw), Image.Resampling.LANCZOS), f"p2z27 repaint {slug} (v0.4.0)"),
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
    cmp_path = OUT / "p2z27-base-p2z26-p2z27.png"
    compare.save(cmp_path)
    record(cmp_path, cmp_path, "base vs p2z26 vs p2z27 for each variant")

    gen = {
        "schema": "map-pilot-05-p2z27-hero-repaint-generation-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "CANDIDATE_UNREVIEWED",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.4.0",
        "tool": "image_edit (multi-image reference edit)",
        "model_version": "seedream_5.5",
        "records": records,
        "rejected_attempts": REJECTED,
    }
    gen_path = ROOT / "outputs" / "generation-records-hero-repaint-p2z27.json"
    gen_path.write_text(json.dumps(gen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    record(gen_path, gen_path, "p2z27 generation record")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
        "prompt_version": "0.4.0",
        "tool": "image_edit",
        "model_version": "seedream_5.5",
        "base_harness": "godot-harness-p2z24-hero-tilt40",
        "building_tilt_from_vertical_deg": 40.0,
        "verdict": "G0 CONDITIONAL PASS (hand-painted 4/4, framing/proportions closer to base than p2z26; residual: eave/shadow width, annex slightly narrower, stone-shingle shadow near right edge) - human art review still required",
        "candidate_status": {slug: STATUS[slug] for slug, _ in CANDIDATES},
        "metrics": metrics,
        "rejected_attempts": REJECTED,
        "files": files,
    }
    (OUT / "p2z27-evidence-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}")
    print(json.dumps(metrics, ensure_ascii=False))


if __name__ == "__main__":
    main()