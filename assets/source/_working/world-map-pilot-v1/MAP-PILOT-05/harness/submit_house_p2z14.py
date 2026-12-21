#!/usr/bin/env python3
"""Submit MAP-PILOT-05 p2z14 reference-guided house candidates to ComfyUI.

Prompt authority:
  prompts/buildings/oblique-village-house-reference-v0.1.md
  MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE@0.1.0

All outputs are DRAFT CANDIDATE source images. This script does not approve
assets, update manifests/assets.yaml, create releases, or modify the game repo.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import re
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[4]
PROMPT_FILE = "prompts/buildings/oblique-village-house-reference-v0.1.md"
PROMPT_MD = REPO / PROMPT_FILE
REF_DIR = ROOT / "validation" / "buildings-p2z14" / "reference"
WF_DIR = ROOT / "workflows"
OUT_DIR = ROOT / "outputs"
RECORD = OUT_DIR / "generation-records-house-p2z14.json"
SERVER = "http://10.1.1.200:8188"
CLIENT_ID = "map-pilot-05-p2z14"
POLL_INTERVAL = 2.0
TIMEOUT = 600

VARIANTS = [
    {
        "slug": "cluster-core",
        "seed": 20261401,
        "heading": "### 4.1",
        "reference": "ref-village-core-1024.png",
        "denoise": 0.50,
        "controlnet_strength": 0.68,
    },
    {
        "slug": "south-row-single",
        "seed": 20261402,
        "heading": "### 4.2",
        "reference": "ref-south-row-1024.png",
        "denoise": 0.72,
        "controlnet_strength": 0.42,
    },
    {
        "slug": "east-gable-single",
        "seed": 20261403,
        "heading": "### 4.3",
        "reference": "ref-east-gables-1024.png",
        "denoise": 0.72,
        "controlnet_strength": 0.40,
    },
    {
        "slug": "southwest-cottage-single",
        "seed": 20261404,
        "heading": "### 4.4",
        "reference": "ref-southwest-cottage-1024.png",
        "denoise": 0.76,
        "controlnet_strength": 0.34,
    },
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def http_json(path: str, payload: dict | None = None) -> dict:
    if payload is None:
        data = None
        req = urllib.request.Request(SERVER + path, method="GET")
    else:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            SERVER + path,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upload_image(path: Path, server_name: str) -> str:
    boundary = f"----monster-p2z14-{uuid.uuid4().hex}"
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    file_bytes = path.read_bytes()
    parts: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )

    add_field("type", "input")
    add_field("overwrite", "true")
    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="image"; filename="{server_name}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode("utf-8")
        + file_bytes
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("ascii"))
    body = b"".join(parts)
    req = urllib.request.Request(
        SERVER + "/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    name = result.get("name")
    if not name:
        raise RuntimeError(f"upload failed for {path}: {result}")
    return name


def wait_for(prompt_id: str) -> dict:
    deadline = time.time() + TIMEOUT
    while time.time() < deadline:
        history = json.loads(http_get(f"/history/{prompt_id}").decode("utf-8"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(POLL_INTERVAL)
    raise TimeoutError(f"prompt {prompt_id} timed out after {TIMEOUT}s")


def build_workflow(
    positive: str,
    negative: str,
    seed: int,
    slug: str,
    image_name: str,
    denoise: float,
    controlnet_strength: float,
) -> dict:
    params = (
        f"1024x1024 batch=1 steps=30 cfg=6.0 dpmpp_2m/karras "
        f"denoise={denoise} tile-controlnet={controlnet_strength}"
    )
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": "sd_xl_base_1.0.safetensors"},
        },
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "8": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "9": {
            "class_type": "ImageScale",
            "inputs": {
                "image": ["8", 0],
                "upscale_method": "lanczos",
                "width": 1024,
                "height": 1024,
                "crop": "disabled",
            },
        },
        "10": {
            "class_type": "VAEEncode",
            "inputs": {"pixels": ["9", 0], "vae": ["1", 2]},
        },
        "11": {
            "class_type": "ControlNetLoader",
            "inputs": {
                "control_net_name": "SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors"
            },
        },
        "12": {
            "class_type": "ControlNetApplyAdvanced",
            "inputs": {
                "positive": ["2", 0],
                "negative": ["3", 0],
                "control_net": ["11", 0],
                "image": ["9", 0],
                "strength": controlnet_strength,
                "start_percent": 0.0,
                "end_percent": 1.0,
                "vae": ["1", 2],
            },
        },
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": 30,
                "cfg": 6.0,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": denoise,
                "model": ["1", 0],
                "positive": ["12", 0],
                "negative": ["12", 1],
                "latent_image": ["10", 0],
            },
        },
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {
            "class_type": "SaveImage",
            "inputs": {
                "filename_prefix": f"monster_p2z14_{slug.replace('-', '_')}",
                "images": ["6", 0],
            },
        },
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 p2z14 {slug}",
            "status": "DRAFT CANDIDATE - not approved, not a cutout sprite, not a release asset",
            "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE",
            "prompt_version": "0.1.0",
            "prompt_file": PROMPT_FILE,
            "seed": seed,
            "variant": slug,
            "reference": image_name,
            "checkpoint": "sd_xl_base_1.0.safetensors",
            "lora": None,
            "controlnet": "SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors",
            "denoise": denoise,
            "controlnet_strength": controlnet_strength,
            "params": params,
            "server": SERVER,
            "executed_prompt_id": None,
            "server_filename": None,
            "output": None,
        },
    }


def write_record(payload: dict) -> None:
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    md = PROMPT_MD.read_text(encoding="utf-8")
    common = extract_text_block(md, "## 3.")
    negative = extract_text_block(md, "## 5.")
    WF_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    uploaded: dict[str, dict] = {}
    for variant in VARIANTS:
        ref_path = REF_DIR / variant["reference"]
        if not ref_path.is_file():
            raise FileNotFoundError(ref_path)
        server_name = f"p2z14-{variant['reference']}"
        if variant["reference"] not in uploaded:
            actual_name = upload_image(ref_path, server_name)
            uploaded[variant["reference"]] = {
                "local_path": ref_path.relative_to(ROOT).as_posix(),
                "sha256": sha256_bytes(ref_path.read_bytes()),
                "server_name": actual_name,
            }
            print(f"UPLOAD {variant['reference']} -> {actual_name}")

    records = []
    if RECORD.exists():
        previous = json.loads(RECORD.read_text(encoding="utf-8"))
        records = previous.get("records", [])

    for variant in VARIANTS:
        slug = variant["slug"]
        seed = variant["seed"]
        out_name = f"house-{slug}-p2z14-{seed}-1024.png"
        out_path = OUT_DIR / out_name
        wf_path = WF_DIR / f"wf-house-{slug}-p2z14-{seed}.json"
        ref_info = uploaded[variant["reference"]]

        base_record = {
            "workflow": wf_path.name,
            "canonical_output": f"outputs/{out_name}",
            "prompt_id_ref": "MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE",
            "prompt_version": "0.1.0",
            "variant": slug,
            "seed": seed,
            "reference": ref_info,
            "checkpoint": "sd_xl_base_1.0.safetensors",
            "lora": None,
            "controlnet": "SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors",
            "denoise": variant["denoise"],
            "controlnet_strength": variant["controlnet_strength"],
            "params": (
                f"1024x1024 steps=30 cfg=6.0 dpmpp_2m/karras "
                f"denoise={variant['denoise']} tile={variant['controlnet_strength']}"
            ),
            "server": SERVER,
            "status": "CANDIDATE_UNREVIEWED",
        }

        if out_path.exists():
            raw = out_path.read_bytes()
            record = {
                **base_record,
                "server_prompt_id": None,
                "server_filename": None,
                "size_bytes": len(raw),
                "sha256": sha256_bytes(raw),
                "note": "skipped: canonical output already present",
            }
            print(f"SKIP {out_name}")
        else:
            body_text = extract_text_block(md, variant["heading"])
            positive = common + "\n\n" + body_text
            wf = build_workflow(
                positive,
                negative,
                seed,
                slug,
                ref_info["server_name"],
                variant["denoise"],
                variant["controlnet_strength"],
            )
            wf_path.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            submitted = http_json("/prompt", {"prompt": {k: v for k, v in wf.items() if k != "_meta"}, "client_id": CLIENT_ID})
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
            image = images[0]
            query = urllib.parse.urlencode({
                "filename": image["filename"],
                "subfolder": image.get("subfolder", ""),
                "type": image.get("type", "output"),
            })
            raw = http_get("/view?" + query)
            out_path.write_bytes(raw)
            digest = sha256_bytes(raw)

            wf["_meta"]["executed_prompt_id"] = prompt_id
            wf["_meta"]["server_filename"] = image["filename"]
            wf["_meta"]["output"] = f"outputs/{out_name}"
            wf_path.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            record = {
                **base_record,
                "server_prompt_id": prompt_id,
                "server_filename": image["filename"],
                "size_bytes": len(raw),
                "sha256": digest,
            }
            print(f"OK {out_name} bytes={len(raw)} sha256={digest[:12]}...")

        records = [r for r in records if r.get("variant") != slug]
        records.append(record)
        records.sort(key=lambda r: r["seed"])
        write_record({
            "schema": "map-pilot-05-p2z14-house-generation-v1",
            "status": "CANDIDATE_UNREVIEWED",
            "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE",
            "prompt_version": "0.1.0",
            "server": SERVER,
            "records": records,
        })

    print(f"\n{len(records)} records -> {RECORD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
