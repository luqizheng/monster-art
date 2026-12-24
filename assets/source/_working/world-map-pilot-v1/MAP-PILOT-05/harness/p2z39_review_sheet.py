# p2z39: archive grid/lifecycle/stress probe shots/perf, equivalence, sheets, manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z39-grid-lifecycle"
OUT = P5 / "validation" / "buildings-p2z39-grid-lifecycle"
OUT.mkdir(parents=True, exist_ok=True)
P38 = P5 / "validation" / "buildings-p2z38-zoom-world"

SHOTS = [
    "p2z39-overview-z025-afternoon-full.png", "p2z39-overview-z025-afternoon-dyn.png",
    "p2z39-village-z050-afternoon-full.png", "p2z39-village-z050-afternoon-dyn.png",
    "p2z39-village-z050-evening-full.png", "p2z39-village-z050-evening-dyn.png",
    "p2z39-river-z050-afternoon-full.png", "p2z39-river-z050-afternoon-dyn.png",
    "p2z39-village-z100-afternoon-full.png", "p2z39-village-z100-afternoon-dyn.png",
    "p2z39-lifecycle-0-initial-dyn.png", "p2z39-lifecycle-1-added-dyn.png",
    "p2z39-lifecycle-2-moved-dyn.png", "p2z39-lifecycle-3-final-dyn.png",
    "p2z39-lifecycle-3-final-rebuilt-dyn.png", "p2z39-lifecycle-3-final-rebuilt-full.png",
    "p2z39-stress-16k-z050-dyn.png",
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
    perf = json.loads((SRC / "shots" / "p2z39-perf-results.json").read_text(encoding="utf-8"))
    (OUT / "p2z39-perf-results.json").write_text(json.dumps(perf, ensure_ascii=False, indent=2), encoding="utf-8")

    def s(fn):
        return SRC / "shots" / fn
    eq = {"schema": "p2z39-grid-lifecycle-equivalence-v1", "status": "CANDIDATE", "cases": {}}
    for tag in ["overview-z025-afternoon", "village-z050-afternoon", "village-z050-evening",
                "river-z050-afternoon", "village-z100-afternoon"]:
        eq["cases"][f"m8-full-vs-dyn-{tag}"] = diff_metrics(
            s(f"p2z39-{tag}-full.png"), s(f"p2z39-{tag}-dyn.png"))
    for tag in ["overview-z025-afternoon", "village-z050-afternoon", "village-z050-evening",
                "river-z050-afternoon", "village-z100-afternoon"]:
        ref = P38 / f"p2z38-{tag}-dyn.png"
        if ref.exists():
            eq["cases"][f"v6-grid-vs-p2z38-dyn-{tag}"] = diff_metrics(ref, s(f"p2z39-{tag}-dyn.png"))
    eq["cases"]["lifecycle-initial-vs-p2z38-dyn"] = diff_metrics(
        P38 / "p2z38-village-z050-afternoon-dyn.png", s("p2z39-lifecycle-0-initial-dyn.png"))
    eq["cases"]["lifecycle-added-minus-initial"] = diff_metrics(
        s("p2z39-lifecycle-0-initial-dyn.png"), s("p2z39-lifecycle-1-added-dyn.png"), want_bbox=True)
    eq["cases"]["lifecycle-final-incremental-vs-rebuilt-dyn"] = diff_metrics(
        s("p2z39-lifecycle-3-final-dyn.png"), s("p2z39-lifecycle-3-final-rebuilt-dyn.png"))
    eq["cases"]["lifecycle-final-incremental-vs-rebuilt-full"] = diff_metrics(
        s("p2z39-lifecycle-3-final-dyn.png"), s("p2z39-lifecycle-3-final-rebuilt-full.png"))
    eq["cases"]["lifecycle-rebuilt-dyn-vs-full"] = diff_metrics(
        s("p2z39-lifecycle-3-final-rebuilt-full.png"), s("p2z39-lifecycle-3-final-rebuilt-dyn.png"))
    (OUT / "p2z39-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(fn):
        return Image.open(SRC / "shots" / fn).convert("RGB")

    sheet([
        (load("p2z39-lifecycle-0-initial-dyn.png"), "lifecycle 0: M8 initial dyn (324 visible)"),
        (load("p2z39-lifecycle-1-added-dyn.png"), "lifecycle 1: +30 sprites +2 houses (356 visible)"),
        (load("p2z39-lifecycle-2-moved-dyn.png"), "lifecycle 2: moved 8 sprites +1 house"),
        (load("p2z39-lifecycle-3-final-dyn.png"), "lifecycle 3: -18 casters incremental (341 visible)"),
        (load("p2z39-lifecycle-3-final-rebuilt-dyn.png"), "lifecycle 3: fresh rebuild dyn (reference)"),
        (load("p2z39-stress-16k-z050-dyn.png"), "stress 16,304 casters z0.50 dyn 0.89 ms / 324 visible"),
    ], 2, "p2z39-grid-lifecycle-sheet.png")
    sheet([
        (load("p2z39-overview-z025-afternoon-dyn.png"), "overview z0.25 dyn 0.51 ms / 1019 visible"),
        (load("p2z39-overview-z025-afternoon-full.png"), "overview z0.25 full ref"),
        (load("p2z39-village-z050-afternoon-dyn.png"), "village z0.50 afternoon dyn (cand 489, cells 20)"),
        (load("p2z39-village-z050-afternoon-full.png"), "village z0.50 afternoon full ref"),
        (load("p2z39-river-z050-afternoon-dyn.png"), "river z0.50 afternoon dyn (cand 515, cells 15)"),
        (load("p2z39-river-z050-afternoon-full.png"), "river z0.50 afternoon full ref"),
        (load("p2z39-village-z100-afternoon-dyn.png"), "village z1.00 dyn (cand 204, cells 6)"),
        (load("p2z39-village-z100-afternoon-full.png"), "village z1.00 full ref"),
    ], 2, "p2z39-regression-sheet.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    H = "harness/godot-harness-p2z39-grid-lifecycle"
    for f in ["project.godot", "main.tscn", "main.gd", "shadow_sun_pipeline.gd",
              "sprite_shadow_coverage_dyn.gdshader", "hero_shadow_coverage_dyn.gdshader",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "shadow_composite.gdshader", "village-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    add("harness/p2z39_review_sheet.py")
    V = "validation/buildings-p2z39-grid-lifecycle"
    for f in ["README.md", "p2z39-equivalence.json", "p2z39-perf-results.json",
              "p2z39-grid-lifecycle-sheet.png", "p2z39-regression-sheet.png"]:
        add(f"{V}/{f}")
    for fn in SHOTS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z39-grid-lifecycle", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z39-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z39 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()