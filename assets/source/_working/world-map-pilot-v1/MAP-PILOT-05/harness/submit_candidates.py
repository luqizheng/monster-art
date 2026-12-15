#!/usr/bin/env python3
"""Submit MAP-PILOT-05 T2I workflows to the ComfyUI server and download candidates.

Stdlib only. Sequential submission to stay within 12GB VRAM. Records every
candidate's server prompt_id, seed, file size and SHA-256 for the pilot README.
Candidates are unapproved source drafts; this script never marks assets approved.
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
RECORD = ROOT / "outputs" / "generation-records.json"

SERVER = "http://10.1.1.200:8188"
POLL_INTERVAL = 2.0
TIMEOUT = 300

# workflow file stem -> canonical output stem
CANON = {
    "tree-a": "nature-tree-a",
    "rock-a": "nature-rock-a",
    "wheat-a": "field-wheat-a",
    "green-a": "field-green-a",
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
    wfs = sorted(WF_DIR.glob("wf-*.json"))
    if not wfs:
        raise SystemExit("no workflow JSONs found")

    for wf_path in wfs:
        wf = json.loads(wf_path.read_text(encoding="utf-8"))
        meta = wf.get("_meta", {})
        seed = meta.get("seed")
        # ComfyUI API treats every top-level key as a node; _meta is a record
        # block only and must be stripped before submission.
        wf_api = {k: v for k, v in wf.items() if k != "_meta"}
        stem_parts = wf_path.stem.split("-")
        # wf-<slug>-<seed>; slug may contain one dash (tree-a)
        slug = "-".join(stem_parts[1:-1])
        canon = CANON[slug]
        out_name = f"{canon}-{seed}-1024.png"
        out_path = OUT_DIR / out_name

        if out_path.exists():
            raw = out_path.read_bytes()
            records.append({
                "workflow": wf_path.name,
                "canonical_output": f"outputs/{out_name}",
                "server_prompt_id": None,
                "seed": seed,
                "prompt_id_ref": meta.get("prompt_id"),
                "prompt_version": meta.get("prompt_version"),
                "size_bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "server_filename": None,
                "note": "skipped: canonical output already present",
            })
            print(f"SKIP {out_name} (exists)")
            continue

        post = {"prompt": wf_api, "client_id": "map-pilot-05"}
        submitted = http_post("/prompt", post)
        prompt_id = submitted.get("prompt_id")
        if not prompt_id:
            raise RuntimeError(f"server rejected {wf_path.name}: {submitted}")

        history = wait_for(prompt_id)
        outputs = history.get("outputs", {})
        images = []
        for node_out in outputs.values():
            images.extend(node_out.get("images", []))
        if not images:
            raise RuntimeError(f"no image output for {prompt_id}")

        img = images[0]
        q = urllib.parse.urlencode({
            "filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"],
        })
        raw = http_get("/view?" + q)
        out_path = OUT_DIR / out_name
        out_path.write_bytes(raw)

        digest = hashlib.sha256(raw).hexdigest()
        records.append({
            "workflow": wf_path.name,
            "canonical_output": f"outputs/{out_name}",
            "server_prompt_id": prompt_id,
            "seed": seed,
            "prompt_id_ref": meta.get("prompt_id"),
            "prompt_version": meta.get("prompt_version"),
            "size_bytes": len(raw),
            "sha256": digest,
            "server_filename": img["filename"],
        })
        print(f"OK {out_name} seed={seed} bytes={len(raw)} sha256={digest[:12]}…")

    RECORD.write_text(json.dumps({"records": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(records)} candidates recorded -> {RECORD.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
