#!/usr/bin/env python3
"""Two quick parameter probes on the p2z24 40deg plaster-tile base (exploration only)."""
from __future__ import annotations
import json, urllib.parse
from pathlib import Path
import submit_hero_repaint_p2z25 as S

EXPLORE = S.ROOT / "validation" / "buildings-p2z25-hero-repaint" / "exploration"

PROBES = [
    {"name": "wc80-nocn-d68", "lora": ("watercolor-style-sdxl-apache20.safetensors", 0.80), "tile": None, "denoise": 0.68, "seed": 20262511},
    {"name": "wc80-tile65-d75", "lora": ("watercolor-style-sdxl-apache20.safetensors", 0.80), "tile": 0.65, "denoise": 0.75, "seed": 20262512},
]

def main():
    md = S.PROMPT_MD.read_text(encoding="utf-8")
    positive = S.extract_text_block(md, "## 3.") + "\n\n" + S.extract_text_block(md, "### 4.1")
    negative = S.extract_text_block(md, "## 5.")
    base_path = S.BASE_DIR / "hero-base-plaster-tile.png"
    img_name = S.upload_image(base_path, "p2z25-base-plaster-tile.png")
    EXPLORE.mkdir(parents=True, exist_ok=True)
    records = []
    for pr in PROBES:
        wf = {
            "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": S.CHECKPOINT}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
            "8": {"class_type": "LoadImage", "inputs": {"image": img_name}},
            "10": {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["1", 2]}},
            "5": {"class_type": "KSampler", "inputs": {
                "seed": pr["seed"], "steps": 30, "cfg": 6.0, "sampler_name": "dpmpp_2m", "scheduler": "karras",
                "denoise": pr["denoise"], "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["10", 0]}},
            "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
            "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": f"monster_p2z25_explore_{pr['name'].replace('-', '_')}", "images": ["6", 0]}},
        }
        if pr["lora"]:
            wf["11"] = {"class_type": "LoraLoader", "inputs": {"lora_name": pr["lora"][0], "strength_model": pr["lora"][1], "strength_clip": pr["lora"][1], "model": ["1", 0], "clip": ["1", 1]}}
            wf["2"]["inputs"]["clip"] = ["11", 1]
            wf["3"]["inputs"]["clip"] = ["11", 1]
            wf["5"]["inputs"]["model"] = ["11", 0]
        if pr["tile"] is not None:
            wf["12"] = {"class_type": "ControlNetLoader", "inputs": {"control_net_name": "SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors"}}
            wf["13"] = {"class_type": "ControlNetApplyAdvanced", "inputs": {"positive": ["2", 0], "negative": ["3", 0], "control_net": ["12", 0], "image": ["8", 0], "strength": pr["tile"], "start_percent": 0.0, "end_percent": 1.0}}
            wf["5"]["inputs"]["positive"] = ["13", 0]
            wf["5"]["inputs"]["negative"] = ["13", 1]
        sub = S.http_json("/prompt", {"prompt": wf, "client_id": "map-pilot-05-p2z25-explore"})
        pid = sub["prompt_id"]
        print("SUBMIT", pr["name"], pid)
        hist = S.wait_for(pid)
        imgs = []
        for node_out in hist.get("outputs", {}).values():
            imgs.extend(node_out.get("images", []))
        image = imgs[0]
        q = urllib.parse.urlencode({"filename": image["filename"], "subfolder": image.get("subfolder", ""), "type": image.get("type", "output")})
        raw = S.http_get("/view?" + q)
        out = EXPLORE / f"house-repaint-explore-{pr['name']}-p2z25-{pr['seed']}-1024.png"
        out.write_bytes(raw)
        records.append({"probe": pr["name"], "lora": pr["lora"], "tile_cn_strength": pr["tile"], "denoise": pr["denoise"], "seed": pr["seed"], "server_prompt_id": pid, "server_filename": image["filename"], "path": out.relative_to(S.ROOT).as_posix(), "bytes": len(raw), "sha256": S.sha256_bytes(raw)})
        print("OK", out.name)
    (EXPLORE / "explore-records-p2z25.json").write_text(json.dumps({"prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT", "prompt_version": "0.2.0", "status": "CANDIDATE_UNREVIEWED", "base": "godot-harness-p2z24-hero-tilt40/shots/hero-base-plaster-tile.png", "records": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
