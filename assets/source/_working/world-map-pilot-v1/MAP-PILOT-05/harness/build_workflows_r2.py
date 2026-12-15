#!/usr/bin/env python3
"""Emit MAP-PILOT-05 R2 ComfyUI workflow JSONs (stdlib only).

R2 uses prompt v1.1.0 revised texts; same SDXL Base T2I graph and params as R1.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

NEG_SPRITE = (
    "photorealistic, macro photography, 3D render, toy plastic look, exaggerated cartoon chibi, "
    "trunk, exposed bole, visible roots, root flare, grass at the base, dirt mound, soil, side view, "
    "three-quarter view, isometric view, oblique view, angled view, low angle, horizon, sky, clouds, "
    "portrait backdrop, circular vignette background, white circle backdrop, landscape scenery, terrain, "
    "hills, slopes, dirt path, road, river, water, pond, village, buildings, fence, characters, animals, "
    "birds, bushes, shrubs, second tree, extra props, pavement, packed stone wall, field of scattered "
    "stones, dark gaps between many rocks, directional sunlight, long cast shadow, strong contrast, dark "
    "black gaps, oversaturated neon green, glossy leaves, text, labels, watermark, UI, frame border, "
    "gradient background"
)

NEG_FIELD = (
    "photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed "
    "botanical photography, 3D render, toy plastic look, wooden planks, plank floor, hay bale, bundle, "
    "basket, farm tool, isometric view, oblique view, angled view, three-quarter perspective, horizon, "
    "sky, clouds, landscape scenery, terrain relief, hills, mounds, slopes, trees, forest, bushes, "
    "shrubs, rocks, stones, dirt paths, roads, tracks, trails, field boundaries, hedgerows, fences, "
    "walls, plot divisions, neighboring plots, map grid, water, rivers, ponds, village, buildings, "
    "characters, animals, workers, machinery, directional sunlight, long cast shadow, dark black gaps, "
    "excessive contrast, oversaturated neon yellow or green, uniform monochrome brown, glossy surfaces, "
    "flowers, text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, "
    "obvious repeating pattern"
)

POS = {
    "tree": (
        "Strict orthographic top-down map view, camera directly overhead at 90 degrees, no perspective, "
        "no tilt. One isolated mature broadleaf tree rendered as a flat overhead map sprite: only the "
        "complete round leaf canopy is visible, trunk and roots are hidden underneath the canopy and do "
        "not appear in frame. Clustered leaf masses in layered natural olive and grass greens with small "
        "branch gaps, soft hand-painted game-map texture, even diffuse daylight from above, no directional "
        "cast shadow. The canopy sits centered on a plain flat uniform neutral light grey empty background, "
        "large empty grey margin on all sides, no ground, no grass, no soil, no other plants, no second "
        "tree, no scene. Single centered game sprite asset, canopy fully visible, clean readable outline."
    ),
    "rock": (
        "Strict orthographic top-down map view, camera directly overhead at 90 degrees, no perspective, "
        "no tilt. One single compact cluster of three to five weathered grey field boulders grouped tightly "
        "together in the center of the frame, rough stone tops with natural cracks and lighter worn "
        "surfaces, faint muted green moss patches, grey-brown stone tones, soft hand-painted game-map "
        "texture, even diffuse daylight from above, no directional cast shadow. Around the cluster is a "
        "large empty plain flat uniform neutral light grey background; no soil mound, no scattered "
        "pebbles, no stones outside the cluster, no grass, no other plants, no ground texture, no scene. "
        "Single centered game sprite asset, whole cluster fully visible with clear empty margin."
    ),
    "wheat": (
        "Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material "
        "swatch, no perspective, no horizon. A ripe wheat field surface sample seen directly from above: "
        "parallel planted rows of mature wheat in pale straw gold and soft amber, with occasional light "
        "green standing-straw patches and natural lighter and darker variation, hand-painted strategy game "
        "terrain texture, short stylized crop strokes, readable row rhythm without photographic detail, "
        "evenly lit flat surface, uniform diffuse daylight, no terrain relief, no boundary wall, no "
        "fence, no path, no props, no objects. The whole square reads as one continuous crop plot material "
        "filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a map "
        "illustration."
    ),
    "green": (
        "Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material "
        "swatch, no perspective, no horizon. A young green seedling crop surface sample seen directly from "
        "above: parallel shallow planted rows of fresh green seedlings, soft grass green and yellow-green "
        "tones with natural variation between row gaps, hand-painted strategy game terrain texture, short "
        "stylized crop strokes, readable row rhythm without photographic detail, evenly lit flat surface, "
        "uniform diffuse daylight, no terrain relief, no boundary wall, no fence, no path, no props, no "
        "objects. The whole square reads as one continuous crop plot material filling the frame edge to "
        "edge, ground texture only, not a landscape, not a scene, not a map illustration."
    ),
}

BATCH = [
    ("tree", "MONSTER-TOP-DOWN-NATURE-SPRITE", "1.1.0", [20261251, 20261252], "tree-a", "monster_r2_nature_tree_a"),
    ("rock", "MONSTER-TOP-DOWN-NATURE-SPRITE", "1.1.0", [20261253, 20261254], "rock-a", "monster_r2_nature_rock_a"),
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.1.0", [20261255, 20261256], "wheat-a", "monster_r2_field_wheat_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.1.0", [20261257, 20261258], "green-a", "monster_r2_field_green_a"),
]


def build(variant, seed, prompt_id, prompt_version, prefix):
    negative = NEG_SPRITE if variant in ("tree", "rock") else NEG_FIELD
    return {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": POS[variant], "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode",
              "inputs": {"text": negative, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage",
              "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 28, "cfg": 6.5, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": 1.0, "model": ["1", 0],
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode",
              "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage",
              "inputs": {"filename_prefix": prefix, "images": ["6", 0]}},
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 R2 {variant} candidate (SDXL Base, T2I, prompt v1.1.0)",
            "params": "1024x1024 batch=1 steps=28 cfg=6.5 dpmpp_2m/karras denoise=1.0; no ControlNet; SDXL Base only",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "seed": seed,
            "round": "R2",
            "executed_prompt_id": None,
            "output": None,
            "status": "DRAFT candidate - not approved, not game content",
        },
    }


def main():
    WF_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for variant, pid, pver, seeds, slug, prefix in BATCH:
        for seed in seeds:
            wf = build(variant, seed, pid, pver, prefix)
            out = WF_DIR / f"wf-{slug}-r2-{seed}.json"
            out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out.name)
    print(f"wrote {len(written)} R2 workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
