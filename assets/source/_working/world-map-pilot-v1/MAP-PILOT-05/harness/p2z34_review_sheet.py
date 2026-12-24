# p2z34: archive bbox optimization shots/perf, compute full-vs-bbox pixel equivalence, build compare sheet.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z34-shadow-bbox"
OUT = P5 / "validation" / "buildings-p2z34-shadow-bbox"
OUT.mkdir(parents=True, exist_ok=True)

CASES = ["mapfit-760", "dense-100", "dense-300", "dense-600"]

def diff_metrics(a, b):
    pa = Image.open(a).convert("RGB").tobytes()
    pb = Image.open(b).convert("RGB").tobytes()
    n = len(pa)
    changed = 0
    gt2 = 0
    maxd = 0
    total = 0
    for i in range(0, n, 3):
        m = max(abs(pa[i] - pb[i]), abs(pa[i + 1] - pb[i + 1]), abs(pa[i + 2] - pb[i + 2]))
        if m > 0:
            changed += 1
            total += m
            if m > 2:
                gt2 += 1
            if m > maxd:
                maxd = m
    return {"changed_pixels": changed, "changed_pct": round(changed * 100.0 / (n / 3), 3),
            "gt2_pixels": gt2, "max_channel_diff": maxd,
            "mean_diff_on_changed": round(total / max(1, changed), 2)}

def main():
    for case in CASES:
        for mode in ["naive", "full", "bbox"]:
            fn = f"p2z34-{case}-{mode}.png"
            shutil.copy2(SRC / "shots" / fn, OUT / fn)
    shutil.copy2(SRC / "shots" / "p2z34-perf-results.json", OUT / "p2z34-perf-results.json")

    eq = {"schema": "p2z34-equivalence-v1", "status": "CANDIDATE",
          "note": "full-screen p2z31 coverage shader vs bounded-quad bbox variant (same scene, same frame)",
          "cases": {}}
    for case in CASES:
        eq["cases"][case] = diff_metrics(SRC / "shots" / f"p2z34-{case}-full.png", SRC / "shots" / f"p2z34-{case}-bbox.png")
    eq["cases"]["dense-600"]["vs_p2z33_unified"] = diff_metrics(
        P5 / "harness" / "godot-harness-p2z33-shadow-perf" / "shots" / "p2z33-dense600-unified.png",
        SRC / "shots" / "p2z34-dense-600-bbox.png")
    (OUT / "p2z34-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=1), encoding="utf-8")

    W, H = 512, 288
    sheet = Image.new("RGB", (W * 2 + 6, H * 2 + 6), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    panels = [("p2z34-mapfit-760-full.png", "A mapfit 760, full-screen quad (19.34 ms)"),
              ("p2z34-mapfit-760-bbox.png", "B mapfit 760, bbox quad (0.76 ms)"),
              ("p2z34-dense-600-full.png", "C dense 600, full-screen quad (15.95 ms)"),
              ("p2z34-dense-600-bbox.png", "D dense 600, bbox quad (0.76 ms)")]
    for i, (fn, label) in enumerate(panels):
        im = Image.open(SRC / "shots" / fn).convert("RGB").resize((W, H), Image.LANCZOS)
        x = (i % 2) * (W + 6)
        y = (i // 2) * (H + 6)
        sheet.paste(im, (x, y))
        dr.rectangle((x + 4, y + 4, x + 400, y + 20), fill=(0, 0, 0))
        dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    sheet.save(OUT / "p2z34-compare.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    for f in ["project.godot", "main.tscn", "main.gd",
              "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_full.gdshader",
              "sprite_shadow_coverage_bbox.gdshader", "hero_shadow_coverage_bbox.gdshader",
              "shadow_composite.gdshader", "forest-layout.json"]:
        add(f"harness/godot-harness-p2z34-shadow-bbox/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"harness/godot-harness-p2z34-shadow-bbox/textures/{f.name}")
    for f in ["p2z34_make_bbox_scene.py", "p2z34_review_sheet.py"]:
        add(f"harness/{f}")
    for f in ["README.md", "p2z34-compare.png", "p2z34-perf-results.json", "p2z34-equivalence.json"]:
        add(f"validation/buildings-p2z34-shadow-bbox/{f}")
    for case in CASES:
        for mode in ["naive", "full", "bbox"]:
            add(f"validation/buildings-p2z34-shadow-bbox/p2z34-{case}-{mode}.png")
    manifest = {"probe": "p2z34-shadow-bbox", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z34-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z34 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()