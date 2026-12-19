#!/usr/bin/env python3
"""Submit MAP-PILOT-05 p2z8 top-down house sprite candidates to ComfyUI.

Prompt authority:
  prompts/buildings/top-down-village-house-sprite-v0.1.md
  MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE@0.1.0

This script only creates DRAFT CANDIDATE source images. It does not approve
assets, update manifests/assets.yaml, or copy outputs into a release.
"""
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[4]
PROMPT_VERSION = "0.1.0"
PROMPT_FILE = "prompts/buildings/top-down-village-house-sprite-v0.1.md"
PROMPT_MD = REPO / PROMPT_FILE
WF_DIR = ROOT / "workflows"
OUT_DIR = ROOT / "outputs"
RECORD = OUT_DIR / "generation-records-house-p2z8.json"
SERVER = "http://10.1.1.200:8188"
CLIENT_ID = "map-pilot-05-p2z8"
POLL_INTERVAL = 2.0
TIMEOUT = 420

VARIANTS = [
    {"slug": "rect-tile", "seed": 20261291, "heading": "### 4.2"},
    {"slug": "rect-shingle", "seed": 20261292, "heading": "### 4.3"},
    {"slug": "rect-thatch", "seed": 20261293, "heading": "### 4.4"},
    {"slug": "lwing-tile", "seed": 20261294, "heading": "### 4.5"},
]


def extract_text_block(markdown: str, heading: str) -> str:
    start = markdown.index(heading)
    rest = markdown[start:]
    match = re.search(r"```text\s*\n(.*?)\n```", rest, re.S)
    if not match:
        raise RuntimeError(f"text block not found after {heading}")
    return match.group(1).strip()


def http_get(path: str) -> bytes:
    with urllib.request.urlopen(SERVER + path, timeout=30) as resp:
        return resp.read()


def http_post(path: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        SERVER + path, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_for(prompt_id: str) -> dict:
    deadline = time.time() + TIMEOUT
    while time.time() < deadline:
        history = json.loads(http_get(f"/history/{prompt_id}").decode("utf-8"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(POLL_INTERVAL)
    raise TimeoutError(f"prompt {prompt_id} timed out after {TIMEOUT}s")


def build_workflow(positive: str, negative: str, seed: int, slug: str) -> dict:
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"},
        },
        "2": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": positive, "clip": ["1", 1]},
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
            "inputs": {
                "filename_prefix": f"monster_p2z8_house_{slug}",
                "images": ["6", 0],
            },
        },
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 p2z8 top-down house {slug}",
            "status": "DRAFT CANDIDATE - not approved, not registered production asset",
            "prompt_id": "MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE",
            "prompt_version": PROMPT_VERSION,
            "prompt_file": PROMPT_FILE,
            "seed": seed,
            "variant": slug,
            "checkpoint": "sd_xl_base_1.0.safetensors",
            "lora": None,
            "controlnet": None,
            "params": "1024x1024 batch=1 steps=28 cfg=6.5 dpmpp_2m/karras denoise=1.0",
            "server": SERVER,
            "executed_prompt_id": None,
            "server_filename": None,
            "output": None,
        },
    }


def main() -> None:
    md = PROMPT_MD.read_text(encoding="utf-8")
    common = extract_text_block(md, "### 4.1")
    negative = extract_text_block(md, "## 5.")
    WF_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    records = []
    for variant in VARIANTS:
        slug = variant["slug"]
        seed = variant["seed"]
        body = extract_text_block(md, variant["heading"])
        positive = common + "\n\n" + body
        wf = build_workflow(positive, negative, seed, slug)
        wf_path = WF_DIR / f"wf-house-{slug}-p2z8-{seed}.json"
        wf_path.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        out_name = f"house-{slug}-p2z8-{seed}-1024.png"
        out_path = OUT_DIR / out_name
        base_record = {
            "workflow": wf_path.name,
            "canonical_output": f"outputs/{out_name}",
            "prompt_id_ref": wf["_meta"]["prompt_id"],
            "prompt_version": wf["_meta"]["prompt_version"],
            "variant": slug,
            "seed": seed,
            "checkpoint": wf["_meta"]["checkpoint"],
            "lora": None,
            "controlnet": None,
            "params": wf["_meta"]["params"],
            "server": SERVER,
            "status": "CANDIDATE_UNREVIEWED",
        }

        if out_path.exists():
            raw = out_path.read_bytes()
            records.append({
                **base_record,
                "server_prompt_id": None,
                "server_filename": None,
                "size_bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "note": "skipped: canonical output already present",
            })
            print(f"SKIP {out_name}")
            continue

        submitted = http_post("/prompt", {"prompt": {k: v for k, v in wf.items() if k != "_meta"},
                                          "client_id": CLIENT_ID})
        prompt_id = submitted.get("prompt_id")
        if not prompt_id:
            raise RuntimeError(f"server rejected {slug}: {submitted}")
        print(f"SUBMIT {slug} seed={seed} prompt_id={prompt_id}")
        history = wait_for(prompt_id)
        images = []
        for node_out in history.get("outputs", {}).values():
            images.extend(node_out.get("images", []))
        if not images:
            raise RuntimeError(f"no image output for {prompt_id}")
        img = images[0]
        query = urllib.parse.urlencode({
            "filename": img["filename"],
            "subfolder": img.get("subfolder", ""),
            "type": img.get("type", "output"),
        })
        raw = http_get("/view?" + query)
        out_path.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()

        # Persist execution identity back into the workflow snapshot.
        wf["_meta"]["executed_prompt_id"] = prompt_id
        wf["_meta"]["server_filename"] = img["filename"]
        wf["_meta"]["output"] = f"outputs/{out_name}"
        wf_path.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        records.append({
            **base_record,
            "server_prompt_id": prompt_id,
            "server_filename": img["filename"],
            "size_bytes": len(raw),
            "sha256": digest,
        })
        print(f"OK {out_name} bytes={len(raw)} sha256={digest[:12]}…")

    RECORD.write_text(json.dumps({
        "schema": "map-pilot-05-p2z8-house-generation-v1",
        "status": "CANDIDATE_UNREVIEWED",
        "prompt_id": "MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE",
        "prompt_version": PROMPT_VERSION,
        "server": SERVER,
        "records": records,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(records)} records -> {RECORD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
