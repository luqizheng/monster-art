#!/usr/bin/env python3
"""Emit MAP-PILOT-05 R5 ComfyUI workflow JSONs (stdlib only).

R5 = LoRA strength isolation scan. Same prompts and sampler口径 as R4
(steps 32, cfg 5.0, dpmpp_2m/karras, 1024x1024); only the P1 LoRA presence /
strength varies:
  - base    : SDXL Base only, no LoRA
  - lora06  : P1 LoRA strength 0.6 (model + clip)
R4 LoRA 0.8 outputs are the third reference condition (already archived).

Prompt IDs/versions unchanged:
- MONSTER-CROP-FIELD-PLOT-TEXTURE@1.2.0 (wheat, green)
- MONSTER-ROCKY-GROUND-TEXTURE@1.0.0 (rock-ground)

All outputs remain DRAFT candidates, not approved game content.
"""
import json
from pathlib import Path

from build_workflows_r3 import POS, NEG

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

LORA_NAME = "dnd-battlemaps-sdxl-base10-fp16.safetensors"
CFG = 5.0
STEPS = 32

# variant, prompt_id, prompt_version, seed, slug, save prefix
BATCH = [
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", 20261271, "wheat-a", "monster_r5_field_wheat_a"),
    ("rockground", "MONSTER-ROCKY-GROUND-TEXTURE", "1.0.0", 20261275, "rock-ground-a", "monster_r5_rock_ground_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", 20261277, "green-a", "monster_r5_field_green_a"),
]

CONDITIONS = ["base", "lora06"]
LORA_STRENGTHS = {"lora06": 0.6}


def build(variant, seed, prompt_id, prompt_version, prefix, condition):
    lora_strength = LORA_STRENGTHS.get(condition)
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"}},
    }
    if condition == "lora06":
        wf["8"] = {"class_type": "LoraLoader", "inputs": {
            "model": ["1", 0], "clip": ["1", 1],
            "lora_name": LORA_NAME,
            "strength_model": lora_strength,
            "strength_clip": lora_strength}}
        clip_ref = ["8", 1]
        model_ref = ["8", 0]
    else:
        clip_ref = ["1", 1]
        model_ref = ["1", 0]

    wf.update({
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": POS[variant], "clip": clip_ref}},
        "3": {"class_type": "CLIPTextEncode",
              "inputs": {"text": NEG[variant], "clip": clip_ref}},
        "4": {"class_type": "EmptyLatentImage",
              "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": STEPS, "cfg": CFG, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": 1.0, "model": model_ref,
            "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode",
              "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage",
              "inputs": {"filename_prefix": prefix, "images": ["6", 0]}},
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 R5 {variant} {condition} candidate (T2I, prompt {prompt_id}@{prompt_version})",
            "params": "1024x1024 batch=1 steps=32 cfg=5.0 dpmpp_2m/karras denoise=1.0; no ControlNet",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "condition": condition,
            "lora_name": LORA_NAME if condition == "lora06" else None,
            "lora_strength_model": lora_strength,
            "lora_strength_clip": lora_strength,
            "seed": seed,
            "round": "R5",
            "executed_prompt_id": None,
            "output": None,
            "status": "DRAFT candidate - not approved, not game content",
        },
    })
    return wf


def main():
    WF_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for variant, pid, pver, seed, slug, prefix in BATCH:
        for condition in CONDITIONS:
            wf = build(variant, seed, pid, pver, prefix, condition)
            out = WF_DIR / f"wf-{slug}-r5-{condition}-{seed}.json"
            out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out.name)
    print(f"wrote {len(written)} R5 workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
