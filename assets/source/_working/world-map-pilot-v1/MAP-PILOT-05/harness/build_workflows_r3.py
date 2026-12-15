#!/usr/bin/env python3
"""Emit MAP-PILOT-05 R3 ComfyUI workflow JSONs (stdlib only).

R3 prompt references:
- MONSTER-CROP-FIELD-PLOT-TEXTURE@1.2.0 (wheat, green)
- MONSTER-ROCKY-GROUND-TEXTURE@1.0.0 (rock-ground)
Tree sprite variant is intentionally not run this round: bare SDXL Base failed
two rounds; pending model / ControlNet decision.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

POS = {
    "wheat": (
        "Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material "
        "swatch, no perspective, no horizon. A ripe wheat ground surface sample seen directly from above: "
        "mature wheat in pale straw gold and soft amber with soft natural tonal patches, short stylized "
        "hand-painted crop strokes, gentle row rhythm that varies in width and spacing, organic "
        "non-uniform density without repeating stripes, strategy game terrain texture, evenly lit flat "
        "surface, uniform diffuse daylight, no terrain relief, no boundary, no fence, no path, no props, "
        "no objects. The whole square reads as one continuous crop plot material filling the frame edge to "
        "edge, ground texture only, not a landscape, not a scene, not a map illustration."
    ),
    "green": (
        "Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material "
        "swatch, no perspective, no horizon. A dense low green crop ground cover sample seen directly from "
        "above: soft fresh grass green and yellow-green short stylized vegetation strokes mixed in organic "
        "clumps and calm open patches, hand-painted strategy game terrain texture, short stylized strokes "
        "without photographic detail, evenly lit flat surface, uniform diffuse daylight, no plot division, "
        "no fence, no path, no props, no objects. The whole square reads as one continuous green ground "
        "material filling the frame edge to edge, ground texture only, not a farm field, not a landscape, "
        "not a scene, not a map illustration."
    ),
    "rockground": (
        "Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material "
        "swatch, no perspective, no horizon. A rocky barren ground surface sample seen directly from "
        "above: weathered grey-brown broken stone slabs and small worn pebbles spread over dry earth with "
        "faint muted moss and dry grass tufts, rough but hand-painted strategy game terrain texture, "
        "natural non-uniform stone sizes and gaps, soft muted grey, tan and olive tones, evenly lit flat "
        "surface, uniform diffuse daylight, no terrain relief, no boulder cluster, no monument stones, no "
        "boundary, no path, no props, no objects. The whole square reads as one continuous rocky ground "
        "material filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a "
        "map illustration."
    ),
}

NEG = {
    "wheat": (
        "photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed "
        "botanical photography, 3D render, toy plastic look, wooden planks, plank floor, hay bale, bundle, "
        "basket, farm tool, isometric view, oblique view, angled view, three-quarter perspective, horizon, "
        "sky, clouds, landscape scenery, terrain relief, hills, mounds, slopes, trees, forest, bushes, "
        "shrubs, rocks, stones, dirt paths, roads, tracks, trails, field boundaries, hedgerows, fences, "
        "walls, plot divisions, neighboring plots, map grid, water, rivers, ponds, village, buildings, "
        "characters, animals, workers, machinery, directional sunlight, long cast shadow, dark black gaps, "
        "excessive contrast, oversaturated neon yellow or green, uniform monochrome brown, glossy surfaces, "
        "flowers, text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, "
        "repeating vertical stripes, uniform stripe pattern, regular banding, identical repeated tuft rows"
    ),
    "green": (
        "photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed "
        "botanical photography, 3D render, toy plastic look, isometric view, oblique view, angled view, "
        "three-quarter perspective, horizon, sky, clouds, landscape scenery, terrain relief, hills, "
        "mounds, slopes, trees, forest, bushes, shrubs, rocks, stones, planted rows, seedling beds, "
        "raised beds, crop tracks, field grid, track grid, plot divisions, neighboring plots, map grid, "
        "dirt paths, roads, trails, hedgerows, fences, walls, water, rivers, ponds, village, buildings, "
        "characters, animals, workers, machinery, directional sunlight, long cast shadow, dark black gaps, "
        "excessive contrast, oversaturated neon green, glossy surfaces, flowers, text, labels, watermark, "
        "UI, frame border, vignette, edge darkening, visible seams, obvious repeating pattern"
    ),
    "rockground": (
        "photorealistic, macro photography, 3D render, toy plastic look, single boulder, isolated rock "
        "cluster, centered stones on an empty background, sprite on a plain backdrop, stone wall, packed "
        "cobbles, flagstone patio, tall cliff, steep slope, raised mound, soil mound, grass lawn, dense "
        "vegetation cover, shrubs, flowers, trees, isometric view, oblique view, angled view, "
        "three-quarter perspective, horizon, sky, clouds, landscape scenery, dirt path, road, track, "
        "trail, fence, wall, plot division, village, buildings, characters, animals, directional sunlight, "
        "long cast shadow, dark black gaps, excessive contrast, oversaturated colors, glossy wet stones, "
        "text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, obvious "
        "repeating pattern"
    ),
}

BATCH = [
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", [20261261, 20261262, 20261263, 20261264], "wheat-a", "monster_r3_field_wheat_a"),
    ("rockground", "MONSTER-ROCKY-GROUND-TEXTURE", "1.0.0", [20261265, 20261266], "rock-ground-a", "monster_r3_rock_ground_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", [20261267, 20261268], "green-a", "monster_r3_field_green_a"),
]


def build(variant, seed, prompt_id, prompt_version, prefix):
    return {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": POS[variant], "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode",
              "inputs": {"text": NEG[variant], "clip": ["1", 1]}},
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
            "name": f"MONSTER MAP-PILOT-05 R3 {variant} candidate (SDXL Base, T2I, prompt {prompt_id}@{prompt_version})",
            "params": "1024x1024 batch=1 steps=28 cfg=6.5 dpmpp_2m/karras denoise=1.0; no ControlNet; SDXL Base only",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "seed": seed,
            "round": "R3",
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
            out = WF_DIR / f"wf-{slug}-r3-{seed}.json"
            out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out.name)
    print(f"wrote {len(written)} R3 workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
