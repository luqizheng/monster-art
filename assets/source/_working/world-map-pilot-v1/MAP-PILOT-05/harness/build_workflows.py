#!/usr/bin/env python3
"""Emit MAP-PILOT-05 ComfyUI API-format workflow JSONs (stdlib only).

Reproducible generator: one SDXL Base text-to-image graph per candidate seed.
Prompts are pinned to prompt IDs/versions recorded in manifests/prompts.yaml.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

NEG_SPRITE = (
    "photorealistic, macro photography, 3D render, toy plastic look, exaggerated cartoon chibi, "
    "isometric view, oblique view, angled view, three-quarter view, side view, horizon, sky, clouds, "
    "landscape scenery, map illustration with terrain, rolling hills, slopes, embankment, dirt path, "
    "road, river, water, pond, village, buildings, fence, characters, animals, birds, flowers in rows, "
    "bushes, shrubs, second tree, extra props, scattered loose stones far from cluster, directional "
    "sunlight, long cast shadow, strong contrast, dark black gaps, oversaturated neon green, glossy "
    "leaves, text, labels, watermark, UI, frame border, vignette, visible background gradient"
)

NEG_FIELD = (
    "photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed "
    "botanical photography, 3D render, toy plastic look, isometric view, oblique view, angled view, "
    "three-quarter perspective, horizon, sky, clouds, landscape scenery, terrain relief, hills, mounds, "
    "slopes, trees, forest, bushes, shrubs, rocks, stones, dirt paths, roads, trails, water, rivers, "
    "ponds, village, buildings, fences, walls, characters, animals, workers, farm machinery, directional "
    "sunlight, long cast shadow, dark black gaps, excessive contrast, oversaturated neon yellow or green, "
    "glossy surfaces, flowers, text, labels, watermark, UI, frame border, vignette, visible seams, "
    "obvious repeating pattern"
)

POS = {
    "tree": (
        "Orthographic top-down view, straight above, no perspective. A single mature broadleaf tree "
        "seen directly from above, complete round-ish canopy filling the center of the frame, clustered "
        "leaf masses in layered natural greens with small gaps revealing dark branches, subtle hand-painted "
        "game-map illustration texture, believable temperate woodland tree, natural daylight from above, "
        "soft even lighting, no cast shadow to one side. The tree stands alone on a plain flat neutral "
        "light grey empty background, no ground texture, no grass, no other plants, no terrain, no scene. "
        "Isolated single game sprite asset, centered, fully visible with clear empty margin around the canopy."
    ),
    "rock": (
        "Orthographic top-down view, straight above, no perspective. One compact cluster of three to five "
        "weathered grey field boulders seen directly from above, rough stone surfaces with natural cracks "
        "and lighter worn tops, faint moss and lichen in muted green patches, muted grey-brown stone tones, "
        "subtle hand-painted game-map illustration texture, natural daylight from above, soft even lighting, "
        "no cast shadow to one side. The rock cluster stands alone on a plain flat neutral light grey empty "
        "background, no soil mound, no grass, no other plants, no terrain, no scene. Isolated single game "
        "sprite asset, centered, fully visible with clear empty margin around the stones."
    ),
    "wheat": (
        "Orthographic top-down view, straight above, flat ground surface, no perspective, no horizon. A "
        "rectangular ripe wheat field seen directly from above, parallel planted rows of golden-yellow "
        "mature wheat, soft straw gold and pale amber tones with natural lighter and darker patches, "
        "hand-painted strategy game terrain texture, short stylized crop strokes, readable row rhythm "
        "without photographic detail, evenly lit flat surface, uniform diffuse daylight, no terrain relief, "
        "no field boundary wall, no fence, no path, no other objects. The whole square reads as one crop "
        "plot surface filling the frame edge to edge, ground texture only, not a landscape, not a scene, "
        "not a map illustration."
    ),
    "green": (
        "Orthographic top-down view, straight above, flat ground surface, no perspective, no horizon. A "
        "rectangular young green crop field seen directly from above, parallel shallow planted rows of "
        "fresh green seedlings, soft grass green and yellow-green tones with natural variation between row "
        "gaps, hand-painted strategy game terrain texture, short stylized crop strokes, readable row rhythm "
        "without photographic detail, evenly lit flat surface, uniform diffuse daylight, no terrain relief, "
        "no field boundary wall, no fence, no path, no other objects. The whole square reads as one crop "
        "plot surface filling the frame edge to edge, ground texture only, not a landscape, not a scene, "
        "not a map illustration."
    ),
}

# variant_key, prompt_id, prompt_version, seeds, file_slug, prefix
BATCH = [
    ("tree", "MONSTER-TOP-DOWN-NATURE-SPRITE", "1.0.0", [20261241, 20261242], "tree-a", "monster_nature_tree_a"),
    ("rock", "MONSTER-TOP-DOWN-NATURE-SPRITE", "1.0.0", [20261243, 20261244], "rock-a", "monster_nature_rock_a"),
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.0.0", [20261245, 20261246], "wheat-a", "monster_field_wheat_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.0.0", [20261247, 20261248], "green-a", "monster_field_green_a"),
]


def build(variant, seed, prompt_id, prompt_version, prefix):
    negative = NEG_SPRITE if variant in ("tree", "rock") else NEG_FIELD
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"},
        },
        "2": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": POS[variant], "clip": ["1", 1]},
        },
        "3": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": negative, "clip": ["1", 1]},
        },
        "4": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": 1024, "height": 1024, "batch_size": 1},
        },
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": 28,
                "cfg": 6.5,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0],
            },
        },
        "6": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["5", 0], "vae": ["1", 2]},
        },
        "7": {
            "class_type": "SaveImage",
            "inputs": {"filename_prefix": prefix, "images": ["6", 0]},
        },
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 {variant} candidate (SDXL Base, T2I)",
            "params": "1024x1024 batch=1 steps=28 cfg=6.5 dpmpp_2m/karras denoise=1.0; no ControlNet; SDXL Base only",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "seed": seed,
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
            out = WF_DIR / f"wf-{slug}-{seed}.json"
            out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out.name)
    print(f"wrote {len(written)} workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
