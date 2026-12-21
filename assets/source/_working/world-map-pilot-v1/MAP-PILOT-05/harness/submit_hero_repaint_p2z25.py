#!/usr/bin/env python3
"""Submit MAP-PILOT-05 p2z25 controlled img2img hero-house repaint (40deg base) to ComfyUI.

Prompt authority:
  prompts/buildings/oblique-village-house-hero-repaint-v0.2.md
  MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.2.0

Inputs are Godot-rendered 40-degree single-house blockouts from
harness/godot-harness-p2z24-hero-tilt40/shots/. All outputs are DRAFT CANDIDATE
source images; nothing is approved or released.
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
PROMPT_FILE = "prompts/buildings/oblique-village-house-hero-repaint-v0.2.md"
PROMPT_MD = REPO / PROMPT_FILE
BASE_DIR = ROOT / "harness" / "godot-harness-p2z24-hero-tilt40" / "shots"
WF_DIR = ROOT / "workflows"
OUT_DIR = ROOT / "outputs"
RECORD = OUT_DIR / "generation-records-hero-repaint-p2z25.json"
SERVER = "http://10.1.1.200:8188"
CLIENT_ID = "map-pilot-05-p2z25-repaint"
POLL_INTERVAL = 2.0
TIMEOUT = 900
CHECKPOINT = "sd_xl_base_1.0.safetensors"
DENOISE = 0.62

VARIANTS = [
    {"variant": "repaint-plaster-tile", "slug": "plaster-tile", "seed": 20262501, "heading": "### 4.1"},
    {"variant": "repaint-stone-shingle", "slug": "stone-shingle", "seed": 20262502, "heading": "### 4.2"},
    {"variant": "repaint-timber-thatch", "slug": "timber-thatch", "seed": 20262503, "heading": "### 4.3"},
    {"variant": "repaint-plaster-tile-wing", "slug": "plaster-tile-wing", "seed": 20262504, "heading": "### 4.4"},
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
    with urllib.request.urlopen(SERVER + path, timeout=60) as resp:
        return resp.read()


def http_json(path: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        SERVER + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upload_image(path: Path, server_name: str) -> str:
    boundary = f"----monster-p2z25-{uuid.uuid4().hex}"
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


def build_workflow(positive: str, negative: str, seed: int, slug: str, image_name: str) -> dict:
    prefix = f"monster_p2z25_repaint_{slug.replace('-', '_')}"
    params = f"1024x1024 batch=1 steps=30 cfg=6.0 dpmpp_2m/karras denoise={DENOISE} img2img"
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": CHECKPOINT},
        },
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "8": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "10": {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["1", 2]}},
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": 30,
                "cfg": 6.0,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": DENOISE,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["10", 0],
            },
        },
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {
            "class_type": "SaveImage",
            "inputs": {"filename_prefix": prefix, "images": ["6", 0]},
        },
        "_meta": {
            "name": f"MONSTER MAP-PILOT-05 p2z25 repaint 40deg {slug}",
            "status": "DRAFT CANDIDATE - not approved, not a cutout sprite, not a release asset",
            "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
            "prompt_version": "0.2.0",
            "prompt_file": PROMPT_FILE,
            "seed": seed,
            "variant": slug,
            "init_image": image_name,
            "checkpoint": CHECKPOINT,
            "lora": None,
            "controlnet": None,
            "denoise": DENOISE,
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
    records: list[dict] = []
    if RECORD.exists():
        previous = json.loads(RECORD.read_text(encoding="utf-8"))
        records = previous.get("records", [])

    for v in VARIANTS:
        slug = v["slug"]
        seed = v["seed"]
        base_path = BASE_DIR / f"hero-base-{slug}.png"
        if not base_path.is_file():
            raise FileNotFoundError(base_path)
        if slug not in uploaded:
            server_name = f"p2z25-base-{slug}.png"
            actual_name = upload_image(base_path, server_name)
            uploaded[slug] = {
                "local_path": base_path.relative_to(ROOT).as_posix(),
                "sha256": sha256_bytes(base_path.read_bytes()),
                "server_name": actual_name,
            }
            print(f"UPLOAD {base_path.name} -> {actual_name}")
        base_info = uploaded[slug]

        out_name = f"house-repaint-{slug}-p2z25-{seed}-1024.png"
        out_path = OUT_DIR / out_name
        wf_path = WF_DIR / f"wf-house-repaint-{slug}-p2z25-{seed}.json"

        base_record = {
            "workflow": wf_path.name,
            "canonical_output": f"outputs/{out_name}",
            "prompt_id_ref": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
            "prompt_version": "0.2.0",
            "variant": v["variant"],
            "seed": seed,
            "init_image": base_info,
            "checkpoint": CHECKPOINT,
            "lora": None,
            "controlnet": None,
            "denoise": DENOISE,
            "params": (
                "1024x1024 batch=1 steps=30 cfg=6.0 dpmpp_2m/karras "
                f"denoise={DENOISE} img2img"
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
            body_text = extract_text_block(md, v["heading"])
            positive = common + "\n\n" + body_text
            wf = build_workflow(positive, negative, seed, slug, base_info["server_name"])
            wf_path.write_text(json.dumps(wf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            submitted = http_json(
                "/prompt",
                {"prompt": {k: val for k, val in wf.items() if k != "_meta"}, "client_id": CLIENT_ID},
            )
            prompt_id = submitted.get("prompt_id")
            if not prompt_id:
                raise RuntimeError(f"server rejected {slug}: {submitted}")
            print(f"SUBMIT {slug} seed={seed} prompt_id={prompt_id}")
            history = wait_for(prompt_id)
            images = []
            for node_out in history.get("outputs", {}).values():
                images.extend(node_out.get("images", []))
            if not images:
                raise RuntimeError(f"no image output for {prompt_id}: {history}")
            image = images[0]
            query = urllib.parse.urlencode(
                {
                    "filename": image["filename"],
                    "subfolder": image.get("subfolder", ""),
                    "type": image.get("type", "output"),
                }
            )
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

        records = [r for r in records if r.get("variant") != v["variant"]]
        records.append(record)
        records.sort(key=lambda r: r["seed"])
        write_record(
            {
                "schema": "map-pilot-05-p2z25-hero-repaint-generation-v1",
                "status": "CANDIDATE_UNREVIEWED",
                "prompt_id": "MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT",
                "prompt_version": "0.2.0",
                "server": SERVER,
                "records": records,
            }
        )

    print(f"\n{len(records)} records -> {RECORD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()