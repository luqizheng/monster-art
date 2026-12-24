# p2z34: prepare bounded-quad shadow optimization harness (per-caster shadow rect = projected bbox).
# Copies p2z33 perf harness assets and p2z31 full-screen coverage shaders (as _full), adds _bbox variants.
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC33 = HERE / "godot-harness-p2z33-shadow-perf"
SRC31 = HERE / "godot-harness-p2z31-sun-shadow-water-overlap"
DST = HERE / "godot-harness-p2z34-shadow-bbox"

PROJECT = '''; Engine configuration file.
; p2z34: bounded-quad shadow optimization (per-caster shadow rect = projected bbox), 1024x576.

config_version=5

[application]

config/name="MONSTER MAP-PILOT-05 p2z34 Shadow BBox Harness"
run/main_scene="res://main.tscn"
config/features=PackedStringArray("4.8", "Forward Plus")

[display]

window/size/viewport_width=1024
window/size/viewport_height=576
window/size/window_width_override=1024
window/size/window_height_override=576

[dotnet]

project/assembly_name="MONSTER MAP-PILOT-05 p2z34 Shadow BBox Harness"

[rendering]

renderer/rendering_method.mobile="forward_plus"
environment/defaults/default_clear_color=Color(0.5, 0.5, 0.5, 1)
'''

def main():
    (DST / "textures").mkdir(parents=True, exist_ok=True)
    (DST / "shots").mkdir(exist_ok=True)
    shutil.copy2(SRC33 / "main.tscn", DST / "main.tscn")
    shutil.copy2(SRC33 / "forest-layout.json", DST / "forest-layout.json")
    shutil.copy2(SRC33 / "shadow_composite.gdshader", DST / "shadow_composite.gdshader")
    # full-screen p2z31 coverage shaders as baseline
    shutil.copy2(SRC31 / "sprite_shadow_coverage.gdshader", DST / "sprite_shadow_coverage_full.gdshader")
    shutil.copy2(SRC31 / "hero_shadow_coverage.gdshader", DST / "hero_shadow_coverage_full.gdshader")
    # bbox variants derive from full shaders by swapping screen coordinate computation
    sp = (SRC31 / "sprite_shadow_coverage.gdshader").read_text(encoding="utf-8")
    sp = sp.replace("uniform vec2 rect_size = vec2(1024.0, 1024.0);",
                    "uniform vec2 rect_size = vec2(1024.0, 1024.0);\nuniform vec2 quad_origin = vec2(0.0, 0.0);")
    sp = sp.replace("\tvec2 screen = UV * rect_size;", "\tvec2 screen = quad_origin + UV * rect_size;")
    (DST / "sprite_shadow_coverage_bbox.gdshader").write_text(sp, encoding="utf-8")
    hp = (SRC31 / "hero_shadow_coverage.gdshader").read_text(encoding="utf-8")
    hp = hp.replace("uniform vec2 rect_size = vec2(1024.0, 1024.0);",
                    "uniform vec2 rect_size = vec2(1024.0, 1024.0);\nuniform vec2 quad_origin = vec2(0.0, 0.0);")
    hp = hp.replace("\tvec2 screen = UV * rect_size;", "\tvec2 screen = quad_origin + UV * rect_size;")
    (DST / "hero_shadow_coverage_bbox.gdshader").write_text(hp, encoding="utf-8")
    for f in sorted((SRC33 / "textures").glob("*.png")):
        shutil.copy2(f, DST / "textures" / f.name)
    (DST / "project.godot").write_text(PROJECT, encoding="utf-8")
    print("p2z34 harness ready:", DST)

if __name__ == "__main__":
    main()