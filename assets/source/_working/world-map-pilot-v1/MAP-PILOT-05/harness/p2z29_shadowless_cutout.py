#!/usr/bin/env python3
"""p2z29 step 1: shadowless p2z29a candidates -> RGBA cutouts, generation record, harness texture copies."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
VAL = ROOT / "validation" / "buildings-p2z29-hero-engine-shadow"
HARNESS = ROOT / "harness" / "godot-harness-p2z29-hero-engine-shadow"
TEX = HARNESS / "textures"
OUT = ROOT / "outputs"

SLUGS = ["plaster-tile", "stone-shingle", "timber-thatch", "plaster-tile-wing"]
TOOL = "image_edit (single-image edit)"
MODEL = "seedream_5.5"
SOURCE_URIS = {
    "plaster-tile": "https://aka.doubaocdn.com/s/qn7UgNMp1U",
    "stone-shingle": "https://aka.doubaocdn.com/s/UJOOoyHShw",
    "timber-thatch": "https://aka.doubaocdn.com/s/kxr8CuEK1U",
    "plaster-tile-wing": "https://aka.doubaocdn.com/s/eQ5IQUV6Ec",
}
ANCHOR = (768, 1002)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def nonbg_bbox(im: Image.Image, thr: int = 18) -> tuple[int, int, int, int]:
    g = im.convert("RGB")
    w, h = g.size
    px = g.load()
    l, t, r, b = w, h, 0, 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r_, g_, b_ = px[x, y]
            if abs(r_ - 127) + abs(g_ - 127) + abs(b_ - 127) > thr:
                l, r = min(l, x), max(r, x)
                t, b = min(t, y), max(b, y)
    return l, t, r, b


def cutout(im: Image.Image, tol: int = 12) -> Image.Image:
    work = im.convert("RGB").copy()
    marker = (255, 0, 255)
    w, h = work.size
    for pt in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if work.getpixel(pt) != marker:
            ImageDraw.floodfill(work, pt, marker, thresh=tol)
    bg = Image.new("L", work.size, 0)
    bgd = bg.load()
    wd = work.load()
    for y in range(h):
        for x in range(w):
            if wd[x, y] == marker:
                bgd[x, y] = 255
    alpha = bg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGB").copy()
    rgba.putalpha(Image.eval(alpha, lambda v: 255 - v))
    return rgba


def main() -> None:
    VAL.mkdir(parents=True, exist_ok=True)
    TEX.mkdir(parents=True, exist_ok=True)

    records = []
    prev = Image.new("RGB", (1024, 1024), (255, 0, 255))
    new = Image.new("RGB", (1024, 1024), (255, 0, 255))
    for i, slug in enumerate(SLUGS):
        src_old = OUT / f"house-repaint-{slug}-p2z27-s5.5-1536.png"
        src_new = OUT / f"house-shadowless-{slug}-p2z29a-s5.5-1536.png"
        old_im = Image.open(src_old)
        new_im = Image.open(src_new).convert("RGB")
        old_bb = nonbg_bbox(old_im)
        new_bb = nonbg_bbox(new_im)
        corners = [new_im.getpixel(p) for p in [(0, 0), (1535, 0), (0, 1535), (1535, 1535)]]
        rgba = cutout(new_im)
        # trim nothing: keep 1536 canvas so anchor (768,1002) stays valid
        cut_path = TEX / f"hero-shadowless-{slug}.png"
        rgba.save(cut_path)
        val_cut = VAL / f"p2z29-shadowless-cutout-{slug}.png"
        shutil.copyfile(cut_path, val_cut)
        # magenta previews (p2z27 cutout reused from p2z28 archive vs p2z29 shadowless cutout)
        for canvas, im_rgba in ((prev, Image.open(ROOT / "validation" / "buildings-p2z28-hero-cutout-scale" / f"p2z28-cutout-{slug}.png").convert("RGBA")), (new, rgba)):
            bgc = Image.new("RGBA", im_rgba.size, (255, 0, 255, 255))
            bgc.alpha_composite(im_rgba)
            canvas.paste(bgc.convert("RGB").resize((512, 512), Image.Resampling.LANCZOS), ((i % 2) * 512, (i // 2) * 512))
        records.append({
            "variant": f"shadowless-{slug}",
            "slug": slug,
            "canonical_output": f"outputs/{src_new.name}",
            "output_size": list(new_im.size),
            "size_bytes": src_new.stat().st_size,
            "sha256": sha256(src_new),
            "prompt_id_ref": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS",
            "prompt_version": "0.1.0",
            "tool": TOOL,
            "model_version": MODEL,
            "seed": None,
            "seed_note": "tool does not expose a seed parameter",
            "requested_size": [1024, 1024],
            "loras": [],
            "controlnet": None,
            "init_image": {
                "local_path": f"outputs/{src_old.name}",
                "sha256": sha256(src_old),
                "nonbg_bbox": list(old_bb),
            },
            "background_corners": [list(c) for c in corners],
            "output_nonbg_bbox": list(new_bb),
            "top_left_preserved": new_bb[:2] == old_bb[:2],
            "cutout": f"harness/godot-harness-p2z29-hero-engine-shadow/textures/{cut_path.name}",
            "archive_cutout": f"validation/buildings-p2z29-hero-engine-shadow/{val_cut.name}",
            "source_uri": SOURCE_URIS[slug],
            "status": "CANDIDATE_UNREVIEWED",
        })
        print(slug, "old", old_bb, "new", new_bb, "corners", corners[0], "top-left preserved", new_bb[:2] == old_bb[:2], cut_path.stat().st_size)

    prev.save(VAL / "p2z29-compare-p2z27-baked-vs-shadowless-magenta.png")
    new.save(VAL / "p2z29-shadowless-cutouts-magenta.png")

    rec = {
        "schema": "map-pilot-05-p2z29-hero-shadowless-generation-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "CANDIDATE_UNREVIEWED",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS",
        "prompt_version": "0.1.0",
        "tool": TOOL,
        "model_version": MODEL,
        "records": records,
    }
    (OUT / "generation-records-hero-shadowless-p2z29.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # backdrops for the Godot harness
    village = ROOT / "validation" / "godot" / "p2z10-m8" / "m8-p2z10-village-wide.png"
    shutil.copyfile(village, TEX / "backdrop_village_1024x576.png")
    grass = Image.open(village).convert("RGB").crop((560, 460, 720, 570)).resize((1024, 1024), Image.Resampling.LANCZOS)
    grass.save(TEX / "backdrop_grass_1024.png")
    print("harness textures ready:", [p.name for p in sorted(TEX.iterdir())])


if __name__ == "__main__":
    main()