# p2z36: archive shots/perf, full-vs-dyn & incremental-vs-fresh equivalence, sheets, manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z36-camera-incremental"
OUT = P5 / "validation" / "buildings-p2z36-camera-incremental"
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = [
    "p2z36-world-cam0-full.png", "p2z36-world-cam0-dyn.png",
    "p2z36-world-cam1-full.png", "p2z36-world-cam1-dyn.png",
    "p2z36-world-cam2-full.png", "p2z36-world-cam2-dyn.png",
    "p2z36-world-pan-end-dyn.png", "p2z36-world-pan-end-full.png",
    "p2z36-village-incremental-dyn-afternoon.png", "p2z36-village-incremental-dyn-evening.png",
    "p2z36-village-incremental-fresh-afternoon.png", "p2z36-village-incremental-fresh-evening.png",
    "p2z36-village-incremental-full-afternoon.png", "p2z36-village-incremental-full-evening.png",
]

def diff_metrics(a, b):
    pa = Image.open(a).convert("RGB").tobytes()
    pb = Image.open(b).convert("RGB").tobytes()
    n = len(pa)
    changed = gt2 = maxd = total = 0
    for i in range(0, n, 3):
        m = max(abs(pa[i] - pb[i]), abs(pa[i + 1] - pb[i + 1]), abs(pa[i + 2] - pb[i + 2]))
        if m > 0:
            changed += 1
            total += m
            if m > 2:
                gt2 += 1
            if m > maxd:
                maxd = m
    return {"changed_pixels": changed, "changed_pct": round(changed * 100.0 / (n / 3), 4),
            "gt2_pixels": gt2, "max_channel_diff": maxd,
            "mean_diff_on_changed": round(total / max(1, changed), 2)}

def sheet(panels, cols, out_name):
    W, H = 512, 288
    rows = (len(panels) + cols - 1) // cols
    s = Image.new("RGB", (W * cols + 4 * (cols - 1), H * rows + 4 * (rows - 1)), (24, 24, 24))
    dr = ImageDraw.Draw(s)
    for i, (fn, label) in enumerate(panels):
        im = Image.open(SRC / "shots" / fn).convert("RGB").resize((W, H), Image.LANCZOS)
        x = (i % cols) * (W + 4)
        y = (i // cols) * (H + 4)
        s.paste(im, (x, y))
        dr.rectangle((x + 4, y + 4, x + 380, y + 20), fill=(0, 0, 0))
        dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    s.save(OUT / out_name)

def main():
    for fn in SHOTS:
        shutil.copy2(SRC / "shots" / fn, OUT / fn)
    shutil.copy2(SRC / "shots" / "p2z36-perf-results.json", OUT / "p2z36-perf-results.json")

    eq = {"schema": "p2z36-equivalence-v1", "status": "CANDIDATE", "cases": {}}
    for i in range(3):
        eq["cases"][f"world-cam{i}"] = diff_metrics(
            SRC / "shots" / f"p2z36-world-cam{i}-full.png", SRC / "shots" / f"p2z36-world-cam{i}-dyn.png")
    eq["cases"]["world-pan-end"] = diff_metrics(
        SRC / "shots" / "p2z36-world-pan-end-full.png", SRC / "shots" / "p2z36-world-pan-end-dyn.png")
    for tag in ["afternoon", "evening"]:
        eq["cases"][f"village-incremental-vs-fresh-{tag}"] = diff_metrics(
            SRC / "shots" / f"p2z36-village-incremental-dyn-{tag}.png",
            SRC / "shots" / f"p2z36-village-incremental-fresh-{tag}.png")
        eq["cases"][f"village-incremental-vs-full-{tag}"] = diff_metrics(
            SRC / "shots" / f"p2z36-village-incremental-dyn-{tag}.png",
            SRC / "shots" / f"p2z36-village-incremental-full-{tag}.png")
    (OUT / "p2z36-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=1), encoding="utf-8")

    sheet([
        ("p2z36-world-cam0-full.png", "cam (0,0) full ref 18.50 ms"),
        ("p2z36-world-cam1-full.png", "cam (620,-180) full ref"),
        ("p2z36-world-cam2-full.png", "cam (-880,420) full ref"),
        ("p2z36-world-cam0-dyn.png", "cam (0,0) dyn culled 0.48 ms"),
        ("p2z36-world-cam1-dyn.png", "cam (620,-180) dyn culled"),
        ("p2z36-world-cam2-dyn.png", "cam (-880,420) dyn culled"),
    ], 3, "p2z36-world-cameras-sheet.png")
    sheet([
        ("p2z36-village-incremental-dyn-afternoon.png", "incremental dyn afternoon (move/scale/flip)"),
        ("p2z36-village-incremental-full-afternoon.png", "full ref afternoon (updated layout)"),
        ("p2z36-village-incremental-dyn-evening.png", "incremental dyn + set_sun evening"),
        ("p2z36-village-incremental-full-evening.png", "full ref evening (updated layout)"),
    ], 2, "p2z36-village-incremental-sheet.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    H = "harness/godot-harness-p2z36-camera-incremental"
    for f in ["project.godot", "main.tscn", "main.gd", "shadow_sun_pipeline.gd",
              "sprite_shadow_coverage_dyn.gdshader", "hero_shadow_coverage_dyn.gdshader",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "shadow_composite.gdshader", "village-scale-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    add("harness/p2z36_review_sheet.py")
    V = "validation/buildings-p2z36-camera-incremental"
    for f in ["README.md", "p2z36-equivalence.json", "p2z36-perf-results.json",
              "p2z36-world-cameras-sheet.png", "p2z36-village-incremental-sheet.png"]:
        add(f"{V}/{f}")
    for fn in SHOTS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z36-camera-incremental", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z36-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z36 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()