#!/usr/bin/env python3
"""Validate MONSTER Art manifests and registered asset integrity."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root.resolve()
    errors, warnings = [], []

    def fail(message):
        errors.append(message)

    def yaml_doc(relative):
        path = root / relative
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                fail(f"{relative}: root must be a mapping")
                return {}
            return data
        except Exception as exc:
            fail(f"{relative}: {exc}")
            return {}

    def json_doc(relative):
        try:
            return json.loads((root / relative).read_text(encoding="utf-8"))
        except Exception as exc:
            fail(f"{relative}: {exc}")
            return {}

    def validate(instance, schema, label):
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for err in validator.iter_errors(instance):
            loc = ".".join(map(str, err.path)) or "<root>"
            fail(f"{label} [{loc}]: {err.message}")

    def facts(relative, label):
        if not isinstance(relative, str) or not relative:
            fail(f"{label}: missing path")
            return None
        p = PurePosixPath(relative)
        if p.is_absolute() or ".." in p.parts or "\\" in relative:
            fail(f"{label}: unsafe path {relative}")
            return None
        target = (root / Path(*p.parts)).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            fail(f"{label}: path escapes repository")
            return None
        if not target.is_file():
            fail(f"{label}: file not found: {relative}")
            return None
        content = target.read_bytes()
        return len(content), hashlib.sha256(content).hexdigest()

    asset_schema = json_doc("schemas/asset.schema.json")
    release_schema = json_doc("schemas/release.schema.json")
    assets_doc = yaml_doc("manifests/assets.yaml")
    prompts_doc = yaml_doc("manifests/prompts.yaml")
    releases_doc = yaml_doc("manifests/releases.yaml")

    for schema_name, schema in (("asset", asset_schema), ("release", release_schema)):
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as exc:
            fail(f"{schema_name} schema is invalid: {exc}")
    approved_pattern = asset_schema.get("properties", {}).get("approval", {}).get("properties", {}).get("approved_asset_version", {}).get("pattern")
    if approved_pattern and not re.fullmatch(approved_pattern, "1.0.0"):
        fail("asset schema approved_asset_version pattern must accept a valid semver such as 1.0.0")

    assets = assets_doc.get("assets", [])
    prompts = prompts_doc.get("prompts", [])
    releases = releases_doc.get("releases", [])
    for name, value in (("assets", assets), ("prompts", prompts), ("releases", releases)):
        if not isinstance(value, list):
            fail(f"manifest field {name} must be a list")
    if not isinstance(assets, list): assets = []
    if not isinstance(prompts, list): prompts = []
    if not isinstance(releases, list): releases = []

    prompt_keys, asset_map, release_ids = set(), {}, set()
    for i, prompt in enumerate(prompts):
        label = f"prompts[{i}]"
        if not isinstance(prompt, dict):
            fail(f"{label}: entry must be a mapping")
            continue
        pid, version = prompt.get("id"), prompt.get("version")
        if not isinstance(pid, str) or not pid.strip():
            fail(f"{label}: id must be a non-empty string")
        if not isinstance(version, str) or not __import__("re").fullmatch(r"\d+\.\d+\.\d+", version):
            fail(f"{label}: version must use MAJOR.MINOR.PATCH")
        key = (str(pid or ""), str(version or ""))
        if key in prompt_keys: fail(f"{label}: duplicate prompt {key}")
        prompt_keys.add(key)
        facts(prompt.get("path"), label)

    for i, asset in enumerate(assets):
        label = f"assets[{i}]"
        if not isinstance(asset, dict):
            fail(f"{label}: entry must be a mapping")
            continue
        validate(asset, asset_schema, label)
        aid = asset.get("id")
        if aid in asset_map: fail(f"{label}: duplicate asset ID {aid}")
        asset_map[aid] = asset
        for ref in (asset.get("prompt_refs") if isinstance(asset.get("prompt_refs"), list) else []):
            if isinstance(ref, dict) and (str(ref.get("id", "")), str(ref.get("version", ""))) not in prompt_keys:
                fail(f"{label}: unresolved prompt {ref.get('id')}@{ref.get('version')}")
        actual_hashes = set()
        for j, record in enumerate(asset.get("files") if isinstance(asset.get("files"), list) else []):
            if not isinstance(record, dict): continue
            result = facts(record.get("path"), f"{label}.files[{j}]")
            if result:
                size, digest = result
                actual_hashes.add(digest)
                if record.get("size_bytes") is None:
                    fail(f"{label}.files[{j}]: size_bytes is required for integrity tracking")
                elif record["size_bytes"] != size:
                    fail(f"{label}.files[{j}]: size_bytes mismatch")
                if not record.get("sha256"):
                    fail(f"{label}.files[{j}]: sha256 is required for integrity tracking")
                elif record["sha256"].lower() != digest:
                    fail(f"{label}.files[{j}]: SHA-256 mismatch")
        if asset.get("status") == "approved":
            approval = asset.get("approval") if isinstance(asset.get("approval"), dict) else {}
            if approval.get("actor_type") != "human":
                fail(f"{label}: approved asset needs human approval")
            review_records = [r for r in (asset.get("reviews") if isinstance(asset.get("reviews"), list) else []) if isinstance(r, dict)]
            reviews = {r.get("review_type"): r for r in review_records}
            for kind in ("visual", "technical"):
                review = reviews.get(kind)
                if not review or review.get("decision") != "approved":
                    fail(f"{label}: {kind} review must be approved")
                    continue
                reviewed = {str(x).lower() for x in (review.get("reviewed_file_hashes") if isinstance(review.get("reviewed_file_hashes"), list) else [])}
                if not actual_hashes or reviewed != actual_hashes:
                    fail(f"{label}: {kind} review hashes must match current file hashes exactly")
            approved = {str(x).lower() for x in (approval.get("approved_file_hashes") if isinstance(approval.get("approved_file_hashes"), list) else [])}
            if approval.get("approved_asset_version") != asset.get("asset_version"):
                fail(f"{label}: approved_asset_version must match asset_version")
            if not actual_hashes or approved != actual_hashes:
                fail(f"{label}: approval hashes must match current file hashes exactly")

    for i, release in enumerate(releases):
        label = f"releases[{i}]"
        if not isinstance(release, dict):
            fail(f"{label}: entry must be a mapping")
            continue
        validate(release, release_schema, label)
        rid = release.get("release_id")
        if rid in release_ids: fail(f"{label}: duplicate release ID {rid}")
        release_ids.add(rid)
        if release.get("status") == "published":
            publisher = release.get("publisher") if isinstance(release.get("publisher"), dict) else {}
            if publisher.get("actor_type") != "human" or not publisher.get("actor_id"):
                fail(f"{label}: published release needs a human publisher")
            if not release.get("published_at"): fail(f"{label}: published release needs published_at")
        export_record = release.get("export")
        if isinstance(export_record, dict) and export_record.get("path"):
            export_result = facts(export_record.get("path"), f"{label}.export")
            if export_result:
                export_size, export_digest = export_result
                if export_record.get("sha256", "").lower() != export_digest:
                    fail(f"{label}.export: SHA-256 mismatch")
                if export_record.get("size_bytes") != export_size:
                    fail(f"{label}.export: size_bytes mismatch")
        seen = set()
        for j, item in enumerate(release.get("assets") if isinstance(release.get("assets"), list) else []):
            if not isinstance(item, dict): continue
            aid = item.get("asset_id")
            if aid in seen: fail(f"{label}: duplicate asset {aid}")
            seen.add(aid)
            source = asset_map.get(aid)
            if release.get("status") == "published":
                if source is None:
                    fail(f"{label}: published release references unknown asset {aid}")
                    continue
                if source.get("status") != "approved": fail(f"{label}: asset {aid} is not approved")
                if source.get("asset_version") != item.get("asset_version"):
                    fail(f"{label}: version mismatch for {aid}")
            for k, file_record in enumerate(item.get("files") if isinstance(item.get("files"), list) else []):
                if not isinstance(file_record, dict): continue
                result = facts(file_record.get("path"), f"{label}.assets[{j}].files[{k}]")
                if result:
                    size, digest = result
                    if file_record.get("sha256", "").lower() != digest:
                        fail(f"{label}.assets[{j}].files[{k}]: SHA-256 mismatch")
                    if file_record.get("size_bytes") is not None and file_record["size_bytes"] != size:
                        fail(f"{label}.assets[{j}].files[{k}]: size_bytes mismatch")
                    if source and release.get("status") == "published":
                        allowed = {(f.get("path"), str(f.get("sha256", "")).lower())
                                   for f in (source.get("files") if isinstance(source.get("files"), list) else []) if isinstance(f, dict)}
                        if (file_record.get("path"), file_record.get("sha256", "").lower()) not in allowed:
                            fail(f"{label}: published file differs from approved asset {aid}")

    if not assets: warnings.append("asset registry empty; no real asset files were checked")
    if not releases: warnings.append("release registry empty; no release package or Godot import was checked")
    print(f"MONSTER Art validation: {len(errors)} error(s), {len(warnings)} warning(s)")
    for item in warnings: print("WARNING:", item)
    for item in errors: print("ERROR:", item)
    if errors: return 1
    print("PASS: manifests, schemas, prompt references, approval gates, and registered file hashes are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
