#!/usr/bin/env python3
"""Emit MAP-PILOT-05 R6 ComfyUI workflow JSONs (stdlib only).

R6 = watercolor style LoRA probe on bare SDXL Base. Same prompts and sampler
口径 as R5 (steps 32, cfg 5.0, dpmpp_2m/karras, 1024x1024), same seeds:
  - wc : SDXL Base + ostris watercolor LoRA, strength 1.0 (model + clip)
The bare-base reference images are the R5 `base` condition (already archived),
so R6 emits only the wc condition.

Prompt IDs/versions unchanged:
- MONSTER-CROP-FIELD-PLOT-TEXTURE@1.2.0 (wheat, green)
- MONSTER-ROCKY-GROUND-TEXTURE@1.0.0 (rock-ground)

LoRA source: ostris/watercolor_style_lora_sdxl (apache-2.0, candidate; license
still pending human/legal review before any production use). No trigger word per
model card; prompt text unchanged from R5 for a clean A/B.

All outputs remain DRAFT candidates, not approved game content.
"""
import json
from pathlib import Path

from build_workflows_r3 import POS, NEG

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"

LORA_NAME = "watercolor-style-sdxl-apache20.safetensors"
LORA_STRENGTH = 1.0
CFG = 5.0
STEPS = 32

# variant, prompt_id, prompt_version, seed, slug, save prefix
BATCH = [
    ("wheat", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", 20261271, "wheat-a", "monster_r6_field_wheat_a"),
    ("rockground", "MONSTER-ROCKY-GROUND-TEXTURE", "1.0.0", 20261275, "rock-ground-a", "monster_r6_rock_ground_a"),
    ("green", "MONSTER-CROP-FIELD-PLOT-TEXTURE", "1.2.0", 20261277, "green-a", "monster_r6_field_green_a"),
]


def build(variant, seed, prompt_id, prompt_version, prefix):
    wf = {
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
            "name": f"MONSTER MAP-PILOT-05 R6 {variant} wc candidate (T2I, prompt {prompt_id}@{prompt_version})",
            "params": "1024x1024 batch=1 steps=32 cfg=5.0 dpmpp_2m/karras denoise=1.0; watercolor LoRA 1.0; no ControlNet",
            "prompt_id": prompt_id,
            "prompt_version": prompt_version,
            "condition": "wc",
            "lora_name": LORA_NAME,
            "lora_strength_model": LORA_STRENGTH,
            "lora_strength_clip": LORA_STRENGTH,
            "seed": seed,
            "round": "R6",
            "executed_prompt_id": None,
            "output": None,
            "status": "DRAFT candidate - not approved, not game content",
        },
    }
    return wf


def main():
    WF_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for variant, pid, pver, seed, slug, prefix in BATCH:
        wf = build(variant, seed, pid, pver, prefix)
        out = WF_DIR / f"wf-{slug}-r6-wc-{seed}.json"
        out.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(out.name)
    print(f"wrote {len(written)} R6 workflows:")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
