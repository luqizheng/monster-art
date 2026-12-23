# p2z33: archive perf shots/results, build compare sheet and evidence manifest.
from pathlib import Path
from PIL import Image, ImageDraw
import shutil, json, hashlib

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC = HERE / "godot-harness-p2z33-shadow-perf"
OUT = P5 / "validation" / "buildings-p2z33-shadow-perf"
OUT.mkdir(parents=True, exist_ok=True)

def main():
    names = ["p2z33-mapfit-naive.png", "p2z33-mapfit-unified.png",
             "p2z33-dense600-naive.png", "p2z33-dense600-unified.png", "p2z33-perf-results.json"]
    for n in names:
        shutil.copy2(SRC / "shots" / n, OUT / n)

    W, H = 512, 288
    sheet = Image.new("RGB", (W * 2 + 6, H * 2 + 6), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    pairs = [("p2z33-mapfit-naive.png", "A mapfit 760 casters, naive"),
             ("p2z33-mapfit-unified.png", "B mapfit 760 casters, unified"),
             ("p2z33-dense600-naive.png", "C dense 600 + 10 houses, naive"),
             ("p2z33-dense600-unified.png", "D dense 600 + 10 houses, unified")]
    for i, (fn, label) in enumerate(pairs):
        im = Image.open(SRC / "shots" / fn).convert("RGB").resize((W, H), Image.LANCZOS)
        x = (i % 2) * (W + 6)
        y = (i // 2) * (H + 6)
        sheet.paste(im, (x, y))
        dr.rectangle((x + 4, y + 4, x + 350, y + 20), fill=(0, 0, 0))
        dr.text((x + 8, y + 7), label, fill=(255, 255, 255))
    sheet.save(OUT / "p2z33-compare.png")

    entries = []
    def add(path):
        p = P5 / path
        entries.append({"path": path.replace("\\", "/"), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size})
    harness = SRC
    for f in ["project.godot", "main.tscn", "main.gd", "sprite_shadow_coverage.gdshader",
              "hero_shadow_coverage.gdshader", "shadow_composite.gdshader", "forest-layout.json"]:
        add(f"harness/godot-harness-p2z33-shadow-perf/{f}")
    for f in sorted((harness / "textures").glob("*.png")):
        add(f"harness/godot-harness-p2z33-shadow-perf/textures/{f.name}")
    for f in ["p2z33_make_perf_scene.py", "p2z33_review_sheet.py"]:
        add(f"harness/{f}")
    for f in ["README.md", "p2z33-mapfit-naive.png", "p2z33-mapfit-unified.png",
              "p2z33-dense600-naive.png", "p2z33-dense600-unified.png",
              "p2z33-compare.png", "p2z33-perf-results.json"]:
        add(f"validation/buildings-p2z33-shadow-perf/{f}")
    manifest = {"probe": "p2z33-shadow-perf", "status": "CANDIDATE",
                "engine": "Godot 4.8.stable.mono.official.6b1d9928d Forward+ Vulkan",
                "view": [1024, 576], "files": entries}
    (OUT / "p2z33-evidence-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print("p2z33 archived, manifest files:", len(entries))

if __name__ == "__main__":
    main()