# p2z40: archive runtime-package verification shots/checks, equivalence, sheet, manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z40-runtime-package"
OUT = P5 / "validation" / "buildings-p2z40-runtime-package"
OUT.mkdir(parents=True, exist_ok=True)
RT = P5 / "runtime" / "sun_shadow"
P39 = P5 / "validation" / "buildings-p2z39-grid-lifecycle"

SHOTS = [
    "p2z40-village-z050-afternoon-full.png", "p2z40-village-z050-afternoon-dyn.png",
    "p2z40-village-z050-evening-full.png", "p2z40-village-z050-evening-dyn.png",
    "p2z40-overview-z025-afternoon-dyn.png", "p2z40-river-z050-afternoon-dyn.png",
    "p2z40-smoke-1-added-dyn.png", "p2z40-smoke-2-removed-dyn.png",
]
PKG_FILES = ["sun_shadow_world.gd", "sprite_shadow_meta.json", "README.md",
             "shadow_composite.gdshader", "sprite_shadow_coverage_dyn.gdshader",
             "sprite_shadow_coverage_full.gdshader", "hero_shadow_coverage_dyn.gdshader",
             "hero_shadow_coverage_full.gdshader"]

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
    check = json.loads((SRC / "shots" / "p2z40-package-check.json").read_text(encoding="utf-8"))
    (OUT / "p2z40-package-check.json").write_text(json.dumps(check, ensure_ascii=False, indent=2), encoding="utf-8")

    def s(fn):
        return SRC / "shots" / fn
    eq = {"schema": "p2z40-runtime-package-equivalence-v1", "status": "CANDIDATE", "cases": {},
          "runtime_package_sha256": {}, "harness_copy_identical": {}}
    # runtime package vs harness copy hashes
    for f in PKG_FILES:
        a = RT / f
        b = SRC / "sun_shadow" / f
        ha = hashlib.sha256(a.read_bytes()).hexdigest() if a.exists() else None
        hb = hashlib.sha256(b.read_bytes()).hexdigest() if b.exists() else None
        eq["runtime_package_sha256"][f] = ha
        eq["harness_copy_identical"][f] = (ha is not None and ha == hb)
    # package dyn vs p2z39 dyn (expect 0 px)
    pairs = [
        ("village-z050-afternoon", "p2z39-village-z050-afternoon-dyn.png"),
        ("village-z050-evening", "p2z39-village-z050-evening-dyn.png"),
        ("overview-z025-afternoon", "p2z39-overview-z025-afternoon-dyn.png"),
        ("river-z050-afternoon", "p2z39-river-z050-afternoon-dyn.png"),
    ]
    for tag, ref in pairs:
        eq["cases"][f"p2z40-dyn-vs-p2z39-dyn-{tag}"] = diff_metrics(
            P39 / ref, s(f"p2z40-{tag}-dyn.png"))
    # full vs dyn within p2z40
    for tag in ["village-z050-afternoon", "village-z050-evening"]:
        eq["cases"][f"p2z40-full-vs-dyn-{tag}"] = diff_metrics(
            s(f"p2z40-{tag}-full.png"), s(f"p2z40-{tag}-dyn.png"))
    eq["cases"]["smoke-added-minus-afternoon-dyn"] = diff_metrics(
        s("p2z40-village-z050-afternoon-dyn.png"), s("p2z40-smoke-1-added-dyn.png"), want_bbox=True)
    eq["cases"]["smoke-removed-vs-afternoon-dyn"] = diff_metrics(
        s("p2z40-village-z050-afternoon-dyn.png"), s("p2z40-smoke-2-removed-dyn.png"))
    (OUT / "p2z40-equivalence.json").write_text(json.dumps(eq, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(fn):
        return Image.open(SRC / "shots" / fn).convert("RGB")

    sheet([
        (load("p2z40-village-z050-afternoon-full.png"), "runtime pkg: village z0.50 afternoon full ref"),
        (load("p2z40-village-z050-afternoon-dyn.png"), "runtime pkg: village z0.50 afternoon dyn (0.53 ms / 324 visible)"),
        (load("p2z40-village-z050-evening-full.png"), "runtime pkg: village z0.50 evening full ref"),
        (load("p2z40-village-z050-evening-dyn.png"), "runtime pkg: village z0.50 evening dyn"),
        (load("p2z40-overview-z025-afternoon-dyn.png"), "runtime pkg: overview z0.25 dyn (1019 visible)"),
        (load("p2z40-river-z050-afternoon-dyn.png"), "runtime pkg: river z0.50 dyn"),
        (load("p2z40-smoke-1-added-dyn.png"), "smoke: +1 meta sprite +1 house via runtime API"),
        (load("p2z40-smoke-2-removed-dyn.png"), "smoke: removed both (vs initial 0 px)"),
    ], 2, "p2z40-package-sheet.png")

    entries = []
    def add(rel_path):
        p = P5 / rel_path
        entries.append({"path": rel_path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    for f in PKG_FILES:
        add(f"runtime/sun_shadow/{f}")
    H = "harness/godot-harness-p2z40-runtime-package"
    for f in ["project.godot", "main.tscn", "main.gd", "village-layout.json", "forest-layout.json"]:
        add(f"{H}/{f}")
    for f in PKG_FILES:
        add(f"{H}/sun_shadow/{f}")
    for f in sorted((SRC / "textures").glob("*.png")):
        add(f"{H}/textures/{f.name}")
    add("harness/p2z40_review_sheet.py")
    V = "validation/buildings-p2z40-runtime-package"
    for f in ["README.md", "p2z40-equivalence.json", "p2z40-package-check.json", "p2z40-package-sheet.png"]:
        add(f"{V}/{f}")
    for fn in SHOTS:
        add(f"{V}/{fn}")
    manifest = {"probe": "p2z40-runtime-package", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z40-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z40 archived, manifest files:", len(entries))
    print(json.dumps(eq, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()