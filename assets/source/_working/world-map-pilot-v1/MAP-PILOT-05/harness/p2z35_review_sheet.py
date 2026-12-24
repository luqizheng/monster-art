# p2z35: archive screenshots/perf/equivalence + contact sheets + evidence manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z35-dynamic-shadow"
OUT = P5 / "validation" / "buildings-p2z35-dynamic-shadow"
OUT.mkdir(parents=True, exist_ok=True)

SCENES = ["village", "dense-600"]
SUNS = ["afternoon", "noon", "evening"]
SWEEPS = ["p2z35-village-sweep-0-afternoon.png", "p2z35-village-sweep-1-noon.png",
          "p2z35-village-sweep-2-evening.png", "p2z35-village-sweep-3-afternoon.png"]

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

def make_sheet(scene, fname):
    W, H = 512, 288
    sheet = Image.new("RGB", (W * 3 + 8, H * 2 + 4), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    for col, sun in enumerate(SUNS):
        for row, mode in enumerate(["full", "dyn"]):
            fn = f"p2z35-{scene}-{sun}-{mode}.png"
            im = Image.open(SRC / "shots" / fn).convert("RGB").resize((W, H), Image.LANCZOS)
            x = col * (W + 4)
            y = row * (H + 4)
            sheet.paste(im, (x, y))
            label = f"{scene} {sun} {'full-screen ref' if mode == 'full' else 'dyn bbox'}"
            dr.rectangle((x + 4, y + 4, x + 300, y + 20), fill=(0, 0, 0))
            dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    sheet.save(OUT / fname)

def main():
    for scene in SCENES:
        for sun in SUNS:
            for mode in ["full", "dyn"]:
                fn = f"p2z35-{scene}-{sun}-{mode}.png"
                shutil.copy2(SRC / "shots" / fn, OUT / fn)
    for fn in SWEEPS:
        shutil.copy2(SRC / "shots" / fn, OUT / fn)
    shutil.copy2(SRC / "shots" / "p2z35-perf-results.json", OUT / "p2z35-perf-results.json")
    make_sheet("village", "p2z35-village-sun-sheet.png")
    make_sheet("dense-600", "p2z35-dense-sun-sheet.png")

    eq = {"schema": "p2z35-equivalence-v1", "status": "CANDIDATE",
          "note": "full-screen reference quad vs dynamic sun-driven bbox, same scene/sun/frame",
          "cases": {}, "sweep_vs_fresh": {}}
    for scene in SCENES:
        eq["cases"][scene] = {}
        for sun in SUNS:
            eq["cases"][scene][sun] = diff_metrics(
                SRC / "shots" / f"p2z35-{scene}-{sun}-full.png",
                SRC / "shots" / f"p2z35-{scene}-{sun}-dyn.png")
    for fn, ref in [("p2z35-village-sweep-0-afternoon.png", "afternoon"),
                    ("p2z35-village-sweep-1-noon.png", "noon"),
                    ("p2z35-village-sweep-2-evening.png", "evening"),
                    ("p2z35-village-sweep-3-afternoon.png", "afternoon")]:
        eq["sweep_vs_fresh"][fn] = diff_metrics(SRC / "shots" / fn, SRC / "shots" / f"p2z35-village-{ref}-dyn.png")
    (OUT / "p2z35-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=1), encoding="utf-8")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    H = "harness/godot-harness-p2z35-dynamic-shadow"
    for f in ["project.godot", "main.tscn", "main.gd", "shadow_sun_pipeline.gd",
              "sprite_shadow_coverage_dyn.gdshader", "hero_shadow_coverage_dyn.gdshader",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "shadow_composite.gdshader", "village-scale-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    for f in ["p2z35_review_sheet.py"]:
        add(f"harness/{f}")
    V = "validation/buildings-p2z35-dynamic-shadow"
    for f in ["README.md", "p2z35-equivalence.json", "p2z35-perf-results.json",
              "p2z35-village-sun-sheet.png", "p2z35-dense-sun-sheet.png"]:
        add(f"{V}/{f}")
    for scene in SCENES:
        for sun in SUNS:
            for mode in ["full", "dyn"]:
                add(f"{V}/p2z35-{scene}-{sun}-{mode}.png")
    for fn in SWEEPS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z35-dynamic-shadow", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z35-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z35 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()