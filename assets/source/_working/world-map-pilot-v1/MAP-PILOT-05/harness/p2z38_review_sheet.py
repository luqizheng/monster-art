# p2z38: archive zoom-world shots/perf, full-vs-dyn & water-cut equivalence, sheets, manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z38-zoom-world"
OUT = P5 / "validation" / "buildings-p2z38-zoom-world"
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = [
    "p2z38-overview-z025-afternoon-full.png", "p2z38-overview-z025-afternoon-dyn.png",
    "p2z38-overview-z025-afternoon-dyn-wateroff.png",
    "p2z38-overview-z025-evening-full.png", "p2z38-overview-z025-evening-dyn.png",
    "p2z38-village-z050-afternoon-full.png", "p2z38-village-z050-afternoon-dyn.png",
    "p2z38-village-z050-evening-full.png", "p2z38-village-z050-evening-dyn.png",
    "p2z38-village-z100-afternoon-full.png", "p2z38-village-z100-afternoon-dyn.png",
    "p2z38-river-z050-afternoon-full.png", "p2z38-river-z050-afternoon-dyn.png",
    "p2z38-river-z050-afternoon-dyn-wateroff.png",
    "p2z38-pan-end-full.png", "p2z38-pan-end-dyn.png",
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
    perf = json.loads((SRC / "shots" / "p2z38-perf-results.json").read_text(encoding="utf-8"))
    (OUT / "p2z38-perf-results.json").write_text(json.dumps(perf, ensure_ascii=False, indent=2), encoding="utf-8")

    eq = {"schema": "p2z38-zoom-world-equivalence-v1", "status": "CANDIDATE",
          "method": "RGB pixelwise diff: full-screen reference vs dynamic bbox+ondemand+cull at same camera/zoom", "cases": {}}
    for tag in ["overview-z025-afternoon", "overview-z025-evening",
                "village-z050-afternoon", "village-z050-evening",
                "village-z100-afternoon", "river-z050-afternoon"]:
        eq["cases"][tag] = diff_metrics(SRC / "shots" / f"p2z38-{tag}-full.png",
                                        SRC / "shots" / f"p2z38-{tag}-dyn.png")
    eq["cases"]["pan-end"] = diff_metrics(SRC / "shots" / "p2z38-pan-end-full.png",
                                          SRC / "shots" / "p2z38-pan-end-dyn.png")
    eq["cases"]["water-cut-river-z050"] = diff_metrics(
        SRC / "shots" / "p2z38-river-z050-afternoon-dyn.png",
        SRC / "shots" / "p2z38-river-z050-afternoon-dyn-wateroff.png", want_bbox=True)
    eq["cases"]["water-cut-overview-z025"] = diff_metrics(
        SRC / "shots" / "p2z38-overview-z025-afternoon-dyn.png",
        SRC / "shots" / "p2z38-overview-z025-afternoon-dyn-wateroff.png", want_bbox=True)
    (OUT / "p2z38-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(fn):
        return Image.open(SRC / "shots" / fn).convert("RGB")

    sheet([
        (load("p2z38-overview-z025-afternoon-dyn.png"), "overview z0.25 afternoon dyn 0.50 ms / 1019 visible (whole world)"),
        (load("p2z38-overview-z025-afternoon-full.png"), "overview z0.25 afternoon full ref 24.23 ms"),
        (load("p2z38-overview-z025-evening-dyn.png"), "overview z0.25 evening dyn (az14 elev44)"),
        (load("p2z38-overview-z025-evening-full.png"), "overview z0.25 evening full ref"),
    ], 2, "p2z38-overview-sheet.png")
    sheet([
        (load("p2z38-village-z050-afternoon-full.png"), "village z0.50 afternoon full ref"),
        (load("p2z38-village-z050-afternoon-dyn.png"), "village z0.50 afternoon dyn 0.49 ms / 324 visible"),
        (load("p2z38-village-z050-evening-full.png"), "village z0.50 evening full ref"),
        (load("p2z38-village-z050-evening-dyn.png"), "village z0.50 evening dyn"),
        (load("p2z38-village-z100-afternoon-full.png"), "village z1.00 afternoon full ref (p2z37 regression)"),
        (load("p2z38-village-z100-afternoon-dyn.png"), "village z1.00 afternoon dyn 0.47 ms / 67 visible"),
        (load("p2z38-river-z050-afternoon-full.png"), "river z0.50 afternoon full ref"),
        (load("p2z38-river-z050-afternoon-dyn.png"), "river z0.50 afternoon dyn 0.48 ms / 304 visible"),
        (load("p2z38-pan-end-full.png"), "pan end z0.50 full ref"),
        (load("p2z38-pan-end-dyn.png"), "pan end z0.50 dyn (pan avg 1.89 ms/frame)"),
    ], 2, "p2z38-zoom-scenes-sheet.png")

    on = load("p2z38-river-z050-afternoon-dyn.png")
    off = load("p2z38-river-z050-afternoon-dyn-wateroff.png")
    bbox = eq["cases"]["water-cut-river-z050"].get("bbox") or [0, 0, 1023, 575]
    cw, ch = 288, 162
    cx = (bbox[0] + bbox[2]) // 2
    cy = (bbox[1] + bbox[3]) // 2
    x0 = max(0, min(1024 - cw, cx - cw // 2))
    y0 = max(0, min(576 - ch, cy - ch // 2))
    box = (x0, y0, x0 + cw, y0 + ch)
    on_c = on.crop(box).resize((cw * 2, ch * 2), Image.LANCZOS)
    off_c = off.crop(box).resize((cw * 2, ch * 2), Image.LANCZOS)
    ov_on = load("p2z38-overview-z025-afternoon-dyn.png")
    ov_off = load("p2z38-overview-z025-afternoon-dyn-wateroff.png")
    sheet([
        (on, "river z0.50 water cut ON (world-space mask)"),
        (off, "river z0.50 water cut OFF"),
        (on_c, f"zoom ON: shadows clipped on river (x{x0}-{x0 + cw} y{y0}-{y0 + ch})"),
        (off_c, "zoom OFF: shadows drawn over river"),
        (ov_on, "overview z0.25 water cut ON"),
        (ov_off, "overview z0.25 water cut OFF"),
    ], 2, "p2z38-water-cut-sheet.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    H = "harness/godot-harness-p2z38-zoom-world"
    for f in ["project.godot", "main.tscn", "main.gd", "shadow_sun_pipeline.gd",
              "sprite_shadow_coverage_dyn.gdshader", "hero_shadow_coverage_dyn.gdshader",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "shadow_composite.gdshader", "village-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    add("harness/p2z38_review_sheet.py")
    V = "validation/buildings-p2z38-zoom-world"
    for f in ["README.md", "p2z38-equivalence.json", "p2z38-perf-results.json",
              "p2z38-overview-sheet.png", "p2z38-zoom-scenes-sheet.png", "p2z38-water-cut-sheet.png"]:
        add(f"{V}/{f}")
    for fn in SHOTS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z38-zoom-world", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z38-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z38 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()