#!/usr/bin/env python3
"""p2z29 step 2: archive copies + comparison sheets (baked p2z27 shadow vs engine-drawn p2z29 shadow)."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
VAL = ROOT / "validation" / "buildings-p2z29-hero-engine-shadow"
HARNESS = ROOT / "harness" / "godot-harness-p2z29-hero-engine-shadow"
SHOTS = HARNESS / "shots"
OUT = ROOT / "outputs"
P2Z28 = ROOT / "validation" / "buildings-p2z28-hero-cutout-scale"

SLUGS = ["plaster-tile", "stone-shingle", "timber-thatch", "plaster-tile-wing"]
ANCHOR = (768, 1002)
BG_LABEL = (240, 236, 228)
INK = (40, 30, 20)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    VAL.mkdir(parents=True, exist_ok=True)
    recorded: list[dict[str, object]] = []

    def record(dst: Path, note: str) -> None:
        recorded.append({"path": dst.relative_to(ROOT).as_posix(), "bytes": dst.stat().st_size, "sha256": sha256(dst), "note": note})

    # 1. archive copies: candidates + Godot shots
    for slug in SLUGS:
        src = OUT / f"house-shadowless-{slug}-p2z29a-s5.5-1536.png"
        dst = VAL / src.name
        shutil.copyfile(src, dst)
        record(dst, f"p2z29a shadowless candidate ({slug}) archived copy")
    for shot in sorted(SHOTS.glob("p2z29-*.png")):
        dst = VAL / shot.name
        shutil.copyfile(shot, dst)
        record(dst, "Godot 4.8 Forward+ screenshot (window mode) of engine-shadow harness")

    # 2. baked vs engine: closeup 2x2 on same grass backdrop
    grass = Image.open(HARNESS / "textures" / "backdrop_grass_1024.png").convert("RGBA")
    baked = grass.copy()
    roots = [(296, 430), (736, 430), (296, 830), (736, 830)]
    k = 0.25
    for slug, tgt in zip(SLUGS, roots):
        sp = Image.open(P2Z28 / f"p2z28-cutout-{slug}.png").convert("RGBA")
        nw = round(sp.width * k)
        s = sp.resize((nw, nw), Image.Resampling.LANCZOS)
        baked.alpha_composite(s, (round(tgt[0] - ANCHOR[0] * k), round(tgt[1] - ANCHOR[1] * k)))
    engine = Image.open(SHOTS / "p2z29-engine-shadow-closeup.png").convert("RGB")
    sheet = Image.new("RGB", (1024 * 2 + 30, 1024 + 46), BG_LABEL)
    d = ImageDraw.Draw(sheet)
    d.text((12, 12), "p2z27 cutout with BAKED painted shadow (p2z28) on grass, k=0.25", fill=INK)
    d.text((1046, 12), "p2z29 shadowless cutout + ENGINE-DRAWN shadow (Godot 4.8, shader strength 0.92), k=0.25", fill=INK)
    sheet.paste(baked.convert("RGB"), (10, 38))
    sheet.paste(engine, (1040, 38))
    cp = VAL / "p2z29-compare-baked-vs-engine-closeup.png"
    sheet.save(cp)
    record(cp, "side-by-side closeup: p2z27 baked shadow (left) vs p2z27 shadowless + engine shadow (right)")

    # 3. baked vs engine: village 1x (full map stacked + zoom crop side by side)
    baked_map = Image.open(P2Z28 / "p2z28-village-map-1x.png").convert("RGB")
    engine_map = Image.open(SHOTS / "p2z29-engine-shadow-village-1x.png").convert("RGB")
    crop = (360, 290, 680, 470)
    z = 2
    cw, ch = (crop[2] - crop[0]) * z, (crop[3] - crop[1]) * z
    y2 = 30 + 576 + 30 + 576 + 26
    sheet2 = Image.new("RGB", (max(1044, 12 + cw * 2 + 18), y2 + ch + 34), BG_LABEL)
    d2 = ImageDraw.Draw(sheet2)
    d2.text((12, 8), "baked shadow (p2z28 village 1x, p2z27 cutouts)", fill=INK)
    sheet2.paste(baked_map, (10, 30))
    d2.text((12, 30 + 576 + 8), "engine shadow (p2z29 Godot 4.8 village 1x, shadowless p2z29a cutouts)", fill=INK)
    sheet2.paste(engine_map, (10, 30 + 576 + 30))
    d2.text((12, y2 - 16), "2x crop: baked (left) vs engine (right)", fill=INK)
    c1 = baked_map.crop(crop).resize((cw, ch), Image.Resampling.LANCZOS)
    c2 = engine_map.crop(crop).resize((cw, ch), Image.Resampling.LANCZOS)
    sheet2.paste(c1, (12, y2 + 4))
    sheet2.paste(c2, (12 + cw + 6, y2 + 4))
    vp = VAL / "p2z29-compare-baked-vs-engine-village-1x.png"
    sheet2.save(vp)
    record(vp, "village 1x comparison: p2z28 baked shadow map (top) vs p2z29 engine shadow map (bottom) + 2x crop")

    # 4. strength variants sheet (crop around house)
    keys = [("070", "0.70 (soft)"), ("092", "0.92 (baseline)"), ("110", "1.10 (deep)")]
    cells = []
    for key, label in keys:
        if not (SHOTS / f"p2z29-strength-{key}.png").exists():
            continue
        im = Image.open(SHOTS / f"p2z29-strength-{key}.png").convert("RGB")
        c = im.crop((182, 350, 842, 1010)).resize((512, 512), Image.Resampling.LANCZOS)
        cells.append((c, label))
    if cells:
        sheet3 = Image.new("RGB", (len(cells) * 522 + 10, 512 + 40), BG_LABEL)
        d3 = ImageDraw.Draw(sheet3)
        for i, (c, label) in enumerate(cells):
            sheet3.paste(c, (10 + i * 522, 32))
            d3.text((14 + i * 522, 10), f"plaster-tile engine shadow strength {label}", fill=INK)
        sp3 = VAL / "p2z29-engine-shadow-strength-sheet.png"
        sheet3.save(sp3)
        record(sp3, "engine shadow strength sweep 0.70 / 0.92 / 1.10 (plaster-tile closeup crop)")

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pilot": "MAP-PILOT-05",
        "step": "p2z29 shadowless hero-house sprites + engine-drawn shadow probe (CANDIDATE)",
        "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS",
        "prompt_version": "0.1.0",
        "engine": {
            "godot": "4.8.stable.mono.official.6b1d9928d",
            "renderer": "Forward+ (Vulkan, window mode)",
            "shader": "harness/godot-harness-p2z29-hero-engine-shadow/hero_shadow.gdshader",
            "shadow_type": "procedural SDF rounded-box footprint contact + cast layer, multiply blended onto ground",
            "params": {
                "footprint_world_units": [34, 24], "yaw": 0.45, "ground_y": 0.766044,
                "offset_contact": [3.0, 2.4], "offset_cast": [8.2, 6.2], "inflate_contact": 0.9, "inflate_cast": 0.3,
                "feather": 2.8, "strength": 0.92, "cast_level": 0.64, "tint": [0.46, 0.43, 0.40], "grain": 0.14,
            },
        },
        "scale": {"closeup_k": 0.25, "village_1x_k": 0.03022, "px_per_world_unit_at_k1": 21.6},
        "anchor_tex_px_1536": list(ANCHOR),
        "status": "CANDIDATE; pending human art review; not registered in assets manifest, no Release",
        "files": recorded,
    }
    (VAL / "p2z29-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("archived", len(recorded), "files ->", VAL.relative_to(ROOT))
    for r in recorded:
        print(" ", r["path"].split("/")[-1], r["bytes"])


if __name__ == "__main__":
    main()