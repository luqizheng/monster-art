# p2z33: prepare performance stress harness for the p2z31 unified shadow pipeline.
# NOT an art asset. Copies the p2z31 coverage shaders + p2z30 naive shader sources reference
# and the 7 available M4 sprites, plus the p2z10 forest layout (1007 nodes) for a realistic map-fit run.
from pathlib import Path
import shutil, json

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
SRC32 = HERE / "godot-harness-p2z32-village-scale"
SRC_P2Z10 = HERE / "godot-harness-p2z10-m8"
DST = HERE / "godot-harness-p2z33-shadow-perf"

FILES = ["main.tscn", "sprite_shadow_coverage.gdshader", "hero_shadow_coverage.gdshader", "shadow_composite.gdshader"]
SPRITES = [
    "l3-tree-broadleaf-3q-b-game-64px-warm.png",
    "l3-tree-broadleaf-3q-c-game-68px-warm.png",
    "l3-tree-conifer-3q-a-game-64px-warm.png",
    "l3-forest-cluster-3q-c-game-144px-warm.png",
    "l3-bush-3q-e-game-32px-warm.png",
    "l3-rock-scree-3q-b-game-50px.png",
    "l3-reed-bundle-a-game-30px-warm.png",
]

PROJECT = '''; Engine configuration file.
; p2z33: performance stress for the p2z31 unified sun-shadow pipeline (1024x576).

config_version=5

[application]

config/name="MONSTER MAP-PILOT-05 p2z33 Shadow Performance Harness"
run/main_scene="res://main.tscn"
config/features=PackedStringArray("4.8", "Forward Plus")

[display]

window/size/viewport_width=1024
window/size/viewport_height=576
window/size/window_width_override=1024
window/size/window_height_override=576

[dotnet]

project/assembly_name="MONSTER MAP-PILOT-05 p2z33 Shadow Performance Harness"

[rendering]

renderer/rendering_method.mobile="forward_plus"
environment/defaults/default_clear_color=Color(0.5, 0.5, 0.5, 1)
'''

def main():
    (DST / "textures").mkdir(parents=True, exist_ok=True)
    (DST / "shots").mkdir(exist_ok=True)
    for f in FILES:
        shutil.copy2(SRC32 / f, DST / f)
    for f in SPRITES + ["backdrop_village_1024x576.png"]:
        shutil.copy2(SRC32 / "textures" / f, DST / "textures" / f)
    shutil.copy2(SRC_P2Z10 / "forest-layout.json", DST / "forest-layout.json")
    (DST / "project.godot").write_text(PROJECT, encoding="utf-8")
    print("p2z33 harness ready:", DST)

if __name__ == "__main__":
    main()