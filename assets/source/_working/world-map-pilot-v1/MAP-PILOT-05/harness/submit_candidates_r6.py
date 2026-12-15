#!/usr/bin/env python3
"""Submit MAP-PILOT-05 R6 workflows and download candidates (stdlib only).

R6 watercolor LoRA probe: bare Base + watercolor LoRA 1.0. Records
prompt_id/seed/condition/size/SHA-256. Outputs remain unapproved source drafts.
"""
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / "workflows"
OUT_DIR = ROOT / "outputs"
RECORD = ROOT / "outputs" / "generation-records-r6.json"

SERVER = "http://10.1.1.200:8188"
POLL_INTERVAL = 2.0
TIMEOUT = 300

CANON = {
    "wheat-a": "field-wheat-a-r6",
    "rock-ground-a": "nature-rock-ground-a-r6",
    "green-a": "field-green-a-r6",
}


def http_get(path):
    with urllib.request.urlopen(SERVER + path, timeout=30) as resp:
        return resp.read()


def http_post(path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        SERVER + path, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_for(prompt_id):
    deadline = time.time() + TIMEOUT
    while time.time() < deadline:
        history = json.loads(http_get(f"/history/{prompt_id}").decode("utf-8"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(POLL_INTERVAL)
    raise TimeoutError(f"prompt {prompt_id} timed out")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    records = []
    wfs = sorted(WF_DIR.glob("wf-*-r6-*.json"))
    if not wfs:
        raise SystemExit("no R6 workflow JSONs found")

    for wf_path in wfs:
        wf = json.loads(wf_path.read_text(encoding="utf-8"))
        meta = wf.get("_meta", {})
        seed = meta.get("seed")
        condition = meta.get("condition")
        wf_api = {k: v for k, v in wf.items() if k != "_meta"}
        parts = wf_path.stem.split("-")
        # wf-<slug>-r6-wc-<seed>
        slug = "-".join(parts[1:-3])
        canon = CANON[slug]
        out_name = f"{canon}-{condition}-{seed}-1024.png"
        out_path = OUT_DIR / out_name

        if out_path.exists():
            raw = out_path.read_bytes()
            records.append({
                "workflow": wf_path.name,
                "canonical_output": f"outputs/{out_name}",
                "server_prompt_id": None,
                "seed": seed,
                "condition": condition,
                "prompt_id_ref": meta.get("prompt_id"),
                "prompt_version": meta.get("prompt_version"),
                "lora_name": meta.get("lora_name"),
                "lora_strength_model": meta.get("lora_strength_model"),
                "lora_strength_clip": meta.get("lora_strength_clip"),
                "size_bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "server_filename": None,
                "note": "skipped: canonical output already present",
            })
            print(f"SKIP {out_name} (exists)")
            continue

        submitted = http_post("/prompt", {"prompt": wf_api, "client_id": "map-pilot-05-r6"})
        prompt_id = submitted.get("prompt_id")
        if not prompt_id:
            raise RuntimeError(f"server rejected {wf_path.name}: {submitted}")

        history = wait_for(prompt_id)
        images = []
        for node_out in history.get("outputs", {}).values():
            images.extend(node_out.get("images", []))
        if not images:
            raise RuntimeError(f"no image output for {prompt_id}")

        img = images[0]
        q = urllib.parse.urlencode({
            "filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"],
        })
        raw = http_get("/view?" + q)
        out_path.write_bytes(raw)
        records.append({
            "workflow": wf_path.name,
            "canonical_output": f"outputs/{out_name}",
            "server_prompt_id": prompt_id,
            "seed": seed,
            "condition": condition,
            "prompt_id_ref": meta.get("prompt_id"),
            "prompt_version": meta.get("prompt_version"),
            "lora_name": meta.get("lora_name"),
            "lora_strength_model": meta.get("lora_strength_model"),
            "lora_strength_clip": meta.get("lora_strength_clip"),
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "server_filename": img["filename"],
        })
        print(f"OK {out_name} seed={seed} cond={condition} bytes={len(raw)} sha256={hashlib.sha256(raw).hexdigest()[:12]}…")

    RECORD.write_text(json.dumps({"records": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(records)} R6 candidates recorded -> {RECORD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
