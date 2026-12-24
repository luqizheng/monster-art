# p2z37: archive M8 full-map backfill shots/perf, full-vs-dyn & water-cut equivalence, sheets, manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z37-m8-backfill"
OUT = P5 / "validation" / "buildings-p2z37-m8-backfill"
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = [
    "p2z37-village-afternoon-full.png", "p2z37-village-afternoon-dyn.png",
    "p2z37-village-noon-full.png", "p2z37-village-noon-dyn.png",
    "p2z37-village-evening-full.png", "p2z37-village-evening-dyn.png",
    "p2z37-river-bank-afternoon-full.png", "p2z37-river-bank-afternoon-dyn.png",
    "p2z37-river-bank-afternoon-dyn-wateroff.png",
    "p2z37-river-bank-evening-full.png", "p2z37-river-bank-evening-dyn.png",
    "p2z37-field-upper-afternoon-full.png", "p2z37-field-upper-afternoon-dyn.png",
    "p2z37-forest-east-afternoon-full.png", "p2z37-forest-east-afternoon-dyn.png",
    "p2z37-pan-end-full.png", "p2z37-pan-end-dyn.png",
]

def diff_metrics(a, b, want_bbox=False):
    pa = Image.open(a).convert("RGB")
    pb = Image.open(b).convert("RGB")
    if pa.size != pb.size:
        return {"error": f"size mismatch {pa.size} vs {pb.size}"}
    w, h = pa.size
    ba = pa.tobytes()
    bb = pb.tobytes()
    n = len(ba)
    changed = gt2 = maxd = total = 0
    minx, miny, maxx, maxy = w, h, -1, -1
    for i in range(0, n, 3):
        m = max(abs(ba[i] - bb[i]), abs(ba[i + 1] - bb[i + 1]), abs(ba[i + 2] - bb[i + 2]))
        if m > 0:
            changed += 1
            total += m
            if m > 2:
                gt2 += 1
            if m > maxd:
                maxd = m
            if want_bbox:
                p = i // 3
                x = p % w
                y = p // w
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
    out = {"changed_pixels": changed, "changed_pct": round(changed * 100.0 / (n / 3), 4),
           "gt2_pixels": gt2, "max_channel_diff": maxd,
           "mean_diff_on_changed": round(total / max(1, changed), 2)}
    if want_bbox:
        out["bbox"] = [minx, miny, maxx, maxy] if maxx >= 0 else None
    return out

def sheet(panels, cols, out_name, W=512, H=288):
    rows = (len(panels) + cols - 1) // cols
    s = Image.new("RGB", (W * cols + 4 * (cols - 1), H * rows + 4 * (rows - 1)), (24, 24, 24))
    dr = ImageDraw.Draw(s)
    for i, (im, label) in enumerate(panels):
        im = im.resize((W, H), Image.LANCZOS)
        x = (i % cols) * (W + 4)
        y = (i // cols) * (H + 4)
        s.paste(im, (x, y))
        dr.rectangle((x + 4, y + 4, x + 500, y + 20), fill=(0, 0, 0))
        dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    s.save(OUT / out_name)

def main():
    for fn in SHOTS:
        shutil.copy2(SRC / "shots" / fn, OUT / fn)
    perf = json.loads((SRC / "shots" / "p2z37-perf-results.json").read_text(encoding="utf-8"))
    perf["terrain_proxy"] = ("M7 stitch-offline-composite-2048x1152 + M7 water/road/field masks "
                             "(water alpha matches shadow cut smoothstep 0.10..0.35) upscaled x2 LANCZOS to 4096x2304")
    (OUT / "p2z37-perf-results.json").write_text(json.dumps(perf, ensure_ascii=False, indent=2), encoding="utf-8")

    eq = {"schema": "p2z37-m8-backfill-equivalence-v1", "status": "CANDIDATE",
          "method": "RGB pixelwise diff: full-screen reference vs dynamic bbox+ondemand+cull", "cases": {}}
    for tag in ["village-afternoon", "village-noon", "village-evening",
                "river-bank-afternoon", "river-bank-evening",
                "field-upper-afternoon", "forest-east-afternoon"]:
        eq["cases"][tag] = diff_metrics(SRC / "shots" / f"p2z37-{tag}-full.png",
                                        SRC / "shots" / f"p2z37-{tag}-dyn.png")
    eq["cases"]["pan-end"] = diff_metrics(SRC / "shots" / "p2z37-pan-end-full.png",
                                          SRC / "shots" / "p2z37-pan-end-dyn.png")
    eq["cases"]["water-cut-on-vs-off"] = diff_metrics(
        SRC / "shots" / "p2z37-river-bank-afternoon-dyn.png",
        SRC / "shots" / "p2z37-river-bank-afternoon-dyn-wateroff.png", want_bbox=True)
    (OUT / "p2z37-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(fn):
        return Image.open(SRC / "shots" / fn).convert("RGB")

    sheet([
        (load("p2z37-village-afternoon-dyn.png"), "village afternoon dyn 0.47 ms / 67 visible"),
        (load("p2z37-village-afternoon-full.png"), "village afternoon full ref 24.10 ms"),
        (load("p2z37-village-noon-dyn.png"), "village noon dyn (az65 elev72)"),
        (load("p2z37-village-noon-full.png"), "village noon full ref"),
        (load("p2z37-village-evening-dyn.png"), "village evening dyn (az14 elev44)"),
        (load("p2z37-village-evening-full.png"), "village evening full ref"),
    ], 2, "p2z37-village-sun-sheet.png")
    sheet([
        (load("p2z37-river-bank-afternoon-full.png"), "river-bank afternoon full ref"),
        (load("p2z37-river-bank-afternoon-dyn.png"), "river-bank afternoon dyn 0.58 ms / 122 visible"),
        (load("p2z37-field-upper-afternoon-full.png"), "field-upper afternoon full ref"),
        (load("p2z37-field-upper-afternoon-dyn.png"), "field-upper afternoon dyn"),
        (load("p2z37-forest-east-afternoon-full.png"), "forest-east afternoon full ref"),
        (load("p2z37-forest-east-afternoon-dyn.png"), "forest-east afternoon dyn"),
        (load("p2z37-pan-end-full.png"), "pan end (-460,-640) full ref"),
        (load("p2z37-pan-end-dyn.png"), "pan end dyn (60-frame pan avg 1.27 ms/f)"),
    ], 2, "p2z37-cameras-sheet.png")

    on = load("p2z37-river-bank-afternoon-dyn.png")
    off = load("p2z37-river-bank-afternoon-dyn-wateroff.png")
    box = (700, 380, 920, 520)
    sheet([
        (on, "river-bank water cut ON (world-space mask)"),
        (off, "river-bank water cut OFF"),
        (on.crop(box), "zoom ON: shadows clipped on river (x700-920 y380-520)"),
        (off.crop(box), "zoom OFF: shadows drawn over river"),
    ], 2, "p2z37-water-cut-sheet.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    H = "harness/godot-harness-p2z37-m8-backfill"
    for f in ["project.godot", "main.tscn", "main.gd", "shadow_sun_pipeline.gd",
              "sprite_shadow_coverage_dyn.gdshader", "hero_shadow_coverage_dyn.gdshader",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "shadow_composite.gdshader", "village-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    add("harness/p2z37_review_sheet.py")
    V = "validation/buildings-p2z37-m8-backfill"
    for f in ["README.md", "p2z37-equivalence.json", "p2z37-perf-results.json",
              "p2z37-village-sun-sheet.png", "p2z37-cameras-sheet.png", "p2z37-water-cut-sheet.png"]:
        add(f"{V}/{f}")
    for fn in SHOTS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z37-m8-backfill", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z37-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z37 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()