#!/usr/bin/env python3
"""p2z28: cut out p2z27 hero-house candidates from flat grey bg, record anchor, and test map-scale readability."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "validation" / "buildings-p2z28-hero-cutout-scale"
SRC = ROOT / "outputs"
MAP = ROOT / "validation" / "godot" / "p2z10-m8" / "m8-p2z10-village-wide.png"
MAP_GRASS = (560, 460, 720, 570)  # clean grass patch from m8-p2z10 village map used as realistic backdrop
DEMO = ROOT / "reference" / "demo" / "demo-handpainted-river-village.png"

SLUGS = ["plaster-tile", "stone-shingle", "timber-thatch", "plaster-tile-wing"]
BASE_ROOT_1024 = (512, 668)  # Godot root position in p2z24 harness (footprint centre on ground)
SCALE = 1536 / 1024  # p2z27 outputs are 1536px
ANCHOR = (int(round(BASE_ROOT_1024[0] * SCALE)), int(round(BASE_ROOT_1024[1] * SCALE)))  # (768, 1002)
BG = (127, 127, 127)
TOL = 12


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def cutout(im: Image.Image) -> Image.Image:
    """Remove flat-grey background connected to the image border; keep building + painted shadow."""
    work = im.convert("RGB").copy()
    marker = (255, 0, 255)
    w, h = work.size
    for pt in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if work.getpixel(pt) != marker:
            # floodfill tolerance is measured against the seed pixel, which is neutral grey 127
            ImageDraw.floodfill(work, pt, marker, thresh=TOL)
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


def content_bbox(rgba: Image.Image) -> tuple[int, int, int, int]:
    return rgba.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox() or (0, 0, rgba.width, rgba.height)


def body_bbox(rgba: Image.Image) -> tuple[int, int, int, int]:
    """Opaque building body bbox (alpha > 200) to estimate footprint width without soft shadow."""
    return rgba.split()[3].point(lambda v: 255 if v > 200 else 0).getbbox() or (0, 0, rgba.width, rgba.height)


def paste_anchored(canvas: Image.Image, sprite: Image.Image, anchor: tuple[int, int], scale: float, target: tuple[int, int]) -> None:
    sw, sh = sprite.size
    nw, nh = max(1, round(sw * scale)), max(1, round(sh * scale))
    s = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
    ax, ay = round(anchor[0] * scale), round(anchor[1] * scale)
    canvas.alpha_composite(s, (round(target[0] - ax), round(target[1] - ay)))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[dict[str, object]] = []

    def record(dst: Path, note: str) -> None:
        files.append({"path": dst.relative_to(ROOT).as_posix(), "bytes": dst.stat().st_size, "sha256": sha256(dst), "note": note})

    sprites: dict[str, Image.Image] = {}
    body_widths: dict[str, int] = {}
    for slug in SLUGS:
        src = SRC / f"house-repaint-{slug}-p2z27-s5.5-1536.png"
        rgba = cutout(Image.open(src))
        dst = OUT / f"p2z28-cutout-{slug}.png"
        rgba.save(dst)
        record(dst, f"p2z27 {slug} cutout (RGBA, bg removed, painted shadow kept as opaque pixels)")
        sprites[slug] = rgba
        bb = body_bbox(rgba)
        body_widths[slug] = bb[2] - bb[0]

    # 1. anchor check sheet (base 1024 root vs p2z27 scaled root)
    base = Image.open(ROOT / "harness" / "godot-harness-p2z24-hero-tilt40" / "shots" / "hero-base-plaster-tile.png").convert("RGB")
    cand = Image.open(SRC / "house-repaint-plaster-tile-p2z27-s5.5-1536.png").convert("RGB")
    def mark(im: Image.Image, pt: tuple[int, int], r: int) -> Image.Image:
        out = im.copy()
        d = ImageDraw.Draw(out)
        x, y = pt
        d.line([(x - r, y), (x + r, y)], fill=(255, 0, 0), width=max(2, r // 12))
        d.line([(x, y - r), (x, y + r)], fill=(255, 0, 0), width=max(2, r // 12))
        d.ellipse([x - r // 4, y - r // 4, x + r // 4, y + r // 4], outline=(0, 255, 255), width=max(2, r // 14))
        return out
    left = mark(base, BASE_ROOT_1024, 44)
    right = mark(cand, ANCHOR, 66)
    panel = 512
    sheet = Image.new("RGB", (panel * 2 + 30, panel + 70), (240, 236, 228))
    d = ImageDraw.Draw(sheet)
    d.text((12, 8), "base p2z24 (1024^2): root (512,668)", fill=(40, 30, 20))
    d.text((panel + 22, 8), "p2z27 plaster-tile (1536^2): scaled root (768,1002)", fill=(40, 30, 20))
    sheet.paste(left.resize((panel, panel), Image.Resampling.LANCZOS), (10, 50))
    sheet.paste(right.resize((panel, panel), Image.Resampling.LANCZOS), (panel + 20, 50))
    ap = OUT / "p2z28-anchor-check.png"
    sheet.save(ap)
    record(ap, "anchor comparison: Godot root (512,668) in 1024 base vs scaled (768,1002) in p2z27")

    # 2. edge / shadow check on grass tile
    grass = Image.open(MAP).convert("RGB").crop(MAP_GRASS).resize((1024, 1024), Image.Resampling.LANCZOS)
    gs = Image.new("RGB", (768 * 2, 768 * 2), BG)
    for i, slug in enumerate(SLUGS):
        tile = grass.resize((768, 768), Image.Resampling.LANCZOS).convert("RGBA")
        sp = sprites[slug].resize((768, 768), Image.Resampling.LANCZOS)
        tile.alpha_composite(sp)
        gs.paste(tile.convert("RGB"), ((i % 2) * 768, (i // 2) * 768))
    ep = OUT / "p2z28-cutout-on-grass.png"
    gs.resize((1024, 1024), Image.Resampling.LANCZOS).save(ep)
    record(ep, "4 cutouts composited on grass texture (2x2) for edge/shadow check")

    # 3. village map 1x preview: paste 4 sprites onto m8-p2z10-village-wide at map scale
    # map scale target: building body width = 34 px (demo houses ~3.3% of map width; 1024*0.033 ~ 34 px)
    TARGET_BODY_W = 34
    mapim = Image.open(MAP).convert("RGBA")
    targets = [(430, 372), (548, 360), (470, 398), (600, 345)]
    uniform_scale = TARGET_BODY_W / body_widths["plaster-tile"]
    scales: dict[str, float] = {slug: round(uniform_scale, 5) for slug in SLUGS}
    for slug, tgt in zip(SLUGS, targets):
        paste_anchored(mapim, sprites[slug], ANCHOR, uniform_scale, tgt)
    mp = OUT / "p2z28-village-map-1x.png"
    mapim.convert("RGB").save(mp)
    record(mp, "4 p2z27 cutouts placed on m8-p2z10 village map at 1x map scale (body width ~34px)")

    # 4. zoom readability sheet: demo reference row + 4 variants x zoom 1x/2x/4x on grass crops
    # display factor 2 applied to both demo refs and our sprites so 1x stays legible on screen
    DISPLAY = 2.0
    CELL_W, CELL_H = 340, 400
    BASE_Y = CELL_H - 112
    zooms = [("1x (map ~37px)", 1.0), ("2x", 2.0), ("4x", 4.0)]
    zoom_sheet = Image.new("RGB", (CELL_W * 3 + 40, (CELL_H + 26) * (len(SLUGS) + 1) + 10), (240, 236, 228))
    zd = ImageDraw.Draw(zoom_sheet)
    demo = Image.open(DEMO).convert("RGB")
    demo_boxes = [(1168, 528, 1238, 612), (1270, 575, 1335, 642), (1172, 482, 1242, 545)]
    DEMO_HOUSE_H = 37  # demo house height in px when scaled to 1024-wide map
    for j, (label, z) in enumerate(zooms):
        c = demo.crop(demo_boxes[j])
        target_h = round(DEMO_HOUSE_H * z * DISPLAY)
        c = c.resize((max(1, round(c.width * target_h / c.height)), target_h), Image.Resampling.LANCZOS)
        bgc = Image.new("RGB", (CELL_W - 10, CELL_H), (226, 218, 205))
        bgc.paste(c, ((bgc.width - c.width) // 2, BASE_Y - target_h))
        zoom_sheet.paste(bgc, (10 + j * (CELL_W + 10), 20))
        zd.text((14 + j * (CELL_W + 10), 4), f"demo ref @ {label}", fill=(40, 30, 20))
    grass_tile = grass.resize((CELL_W - 10, CELL_H), Image.Resampling.LANCZOS)
    for i, slug in enumerate(SLUGS):
        for j, (label, z) in enumerate(zooms):
            ycell = 20 + (i + 1) * (CELL_H + 26)
            g = grass_tile.convert("RGBA")
            paste_anchored(g, sprites[slug], ANCHOR, uniform_scale * z * DISPLAY, ((CELL_W - 10) // 2, BASE_Y))
            zoom_sheet.paste(g.convert("RGB"), (10 + j * (CELL_W + 10), ycell))
            zd.text((14 + j * (CELL_W + 10), ycell - 16), f"{slug} @ {label}", fill=(40, 30, 20))
    zp = OUT / "p2z28-zoom-readability.png"
    zoom_sheet.save(zp)
    record(zp, "zoom readability sheet: demo house refs vs p2z27 cutouts at 1x/2x/4x map scale on grass (2x display)")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "step": "p2z28 cutout + anchor + map-scale readability (CANDIDATE probe)",
        "source_candidates": "validation/buildings-p2z27-hero-repaint / outputs house-repaint-*-p2z27-s5.5-1536.png",
        "anchor": {
            "source_root_px_1024": list(BASE_ROOT_1024),
            "scale_factor": SCALE,
            "p2z27_root_px_1536": list(ANCHOR),
            "note": "anchor = projected footprint centre on ground (Godot root); visually checked on plaster-tile",
        },
        "cutout_rule": f"floodfill neutral grey (127,127,127) with thresh={TOL} connected to border; MinFilter(3)+GaussianBlur(0.8) alpha edge; painted shadow kept opaque",
        "body_width_px_1536": body_widths,
        "map_scale": {"target_body_width_px": TARGET_BODY_W, "scale_factors": scales},
        "status": "CANDIDATE; shadow is baked watercolor shadow from generation (engine shadow rule not yet applied)",
        "files": files,
    }
    (OUT / "p2z28-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(files)} files -> {OUT.relative_to(ROOT)}; body widths {body_widths}; scales {scales}")


if __name__ == "__main__":
    main()