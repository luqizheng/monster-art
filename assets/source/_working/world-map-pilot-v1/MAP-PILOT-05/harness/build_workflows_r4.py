#!/usr/bin/env python3
"""Emit MAP-PILOT-05 R4 ComfyUI workflow JSONs (stdlib only).

R4 = R3 prompts verbatim (no prompt revision) + P1 battle-map SDXL LoRA.
The LoRA is the tool/adaptation layer; prompt IDs and versions stay:
- MONSTER-CROP-FIELD-PLOT-TEXTURE@1.2.0 (wheat, green)
- MONSTER-ROCKY-GROUND-TEXTURE@1.0.0 (rock-ground)

P1 candidate LoRA: dnd-battlemaps-sdxl-base10-fp16.safetensors
Strength 0.8 (model + clip), CFG 5.0, steps 32, 1024x1024, dpmpp_2m/karras.
All outputs remain DRAFT candidates, not approved game content.
"""
import json
from pathlib import Path

from build_workflows_r3 import POS, NEG

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

LORA_NAME = "dnd-battlemaps-sdxl-base10-fp16.safetensors"
LORA_STRENGTH = 0.8
CFG = 5.0
STEPS = 32

BATCH = [
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", [20261271, 20261272, 20261273, 20261274], "wheat-a", "monster_r4_field_wheat_a"),
    ("rockground", "MONSTER-ROCKY-GROUND-TEXTURE", "1.0.0", [20261275, 20261276], "rock-ground-a", "monster_r4_rock_ground_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", [20261277, 20261278], "green-a", "monster_r4_field_green_a"),
]


def build(variant, seed, prompt_id, prompt_version, prefix):
    return {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
        "8": {"class_type": "LoraLoader", "inputs": {
            "model": ["1", 0], "clip": ["1", 1],
            "lora_name": LORA_NAME,
            "strength_model": LORA_STRENGTH,
            "strength_clip": LORA_STRENGTH}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": POS[variant], "clip": ["8", 1]}},
        "3": {"class_type": "CLIPTextEncode",
              "inputs": {"text": NEG[variant], "clip": ["8", 1]}},
        "4": {"class_type": "EmptyLatentImage",
              "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": STEPS, "cfg": CFG, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": 1.0, "model": ["8", 0],
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode",
              "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage",
              "inputs": {"filename_prefix": prefix, "images": ["6", 0]}},
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 R4 {variant} candidate (SDXL Base + P1 LoRA, T2I, prompt {prompt_id}@{prompt_version})",
            "params": "1024x1024 batch=1 steps=32 cfg=5.0 dpmpp_2m/karras denoise=1.0; no ControlNet; SDXL Base + P1 LoRA",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "lora_name": LORA_NAME,
            "lora_strength_model": LORA_STRENGTH,
            "lora_strength_clip": LORA_STRENGTH,
            "seed": seed,
            "round": "R4",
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
            out = WF_DIR / f"wf-{slug}-r4-{seed}.json"
            out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out.name)
    print(f"wrote {len(written)} R4 workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
