#!/usr/bin/env python3
"""Build a deterministic ZIP package from an already-published MONSTER Art release."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
ZIP_TIME = (2020, 1, 1, 0, 0, 0)


class PackageError(Exception):
    pass


def load_yaml(root, relative):
    try:
        value = yaml.safe_load((root / relative).read_text(encoding="utf-8"))
    except Exception as exc:
        raise PackageError(f"Cannot read {relative}: {exc}") from exc
    if not isinstance(value, dict):
        raise PackageError(f"{relative}: root must be a mapping")
    return value


def read_asset_file(root, relative):
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise PackageError(f"Invalid relative path: {relative!r}")
    rel = PurePosixPath(relative)
    if rel.is_absolute() or any(part in ("", ".", "..") for part in rel.parts):
        raise PackageError(f"Unsafe relative path: {relative}")
    candidate = root / Path(*rel.parts)
    if candidate.is_symlink():
        raise PackageError(f"Symbolic links are not packageable: {relative}")
    path = candidate.resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as exc:
        raise PackageError(f"Path escapes repository: {relative}") from exc
    if not path.is_file():
        raise PackageError(f"Missing regular file: {relative}")
    data = path.read_bytes()
    return data, hashlib.sha256(data).hexdigest()


def validate_schema(value, path, label):
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise PackageError(f"Cannot read schema {path}: {exc}") from exc
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = list(validator.iter_errors(value))
    if errors:
        err = errors[0]
        loc = ".".join(map(str, err.path)) or "<root>"
        raise PackageError(f"{label} schema error at {loc}: {err.message}")


def build_package(root, release_id, output):
    root = Path(root).resolve()
    assets_doc = load_yaml(root, "manifests/assets.yaml")
    releases_doc = load_yaml(root, "manifests/releases.yaml")
    assets, releases = assets_doc.get("assets"), releases_doc.get("releases")
    if not isinstance(assets, list) or not isinstance(releases, list):
        raise PackageError("assets and releases must be lists")

    found = [x for x in releases if isinstance(x, dict) and x.get("release_id") == release_id]
    if len(found) != 1:
        raise PackageError(f"Expected one release {release_id}; found {len(found)}")
    release = found[0]
    validate_schema(release, root / "schemas/release.schema.json", release_id)
    publisher = release.get("publisher") or {}
    if release.get("status") != "published":
        raise PackageError("Only an already-published release can be packaged")
    if publisher.get("actor_type") != "human" or not publisher.get("actor_id") or not release.get("published_at"):
        raise PackageError("Published release requires a human publisher and published_at")

    index = {}
    for asset in assets:
        if isinstance(asset, dict):
            aid = asset.get("id")
            if aid in index:
                raise PackageError(f"Duplicate asset ID: {aid}")
            index[aid] = asset

    entries, inventory, archive_names = [], [], set()
    for item in release.get("assets", []):
        aid = item["asset_id"]
        asset = index.get(aid)
        if asset is None:
            raise PackageError(f"Unknown asset: {aid}")
        validate_schema(asset, root / "schemas/asset.schema.json", aid)
        if asset.get("status") != "approved":
            raise PackageError(f"Asset is not approved: {aid}")
        approval = asset.get("approval") or {}
        if approval.get("actor_type") != "human" or not approval.get("actor_id"):
            raise PackageError(f"Asset has no human approval: {aid}")
        if approval.get("approved_asset_version") != asset.get("asset_version") or item["asset_version"] != asset.get("asset_version"):
            raise PackageError(f"Approved/release version mismatch: {aid}")
        reviews = {r.get("review_type"): r for r in asset.get("reviews", []) if isinstance(r, dict)}
        for kind in ("visual", "technical"):
            review = reviews.get(kind, {})
            if review.get("decision") != "approved" or review.get("reviewer_type") != "human" or not review.get("reviewer_id"):
                raise PackageError(f"{aid}: missing human-approved {kind} review")

        actual, source_files = set(), {}
        for source in asset.get("files", []):
            data, digest = read_asset_file(root, source["path"])
            if source.get("sha256", "").lower() != digest:
                raise PackageError(f"Asset source SHA-256 mismatch: {aid}/{source['path']}")
            if source.get("size_bytes") is not None and source["size_bytes"] != len(data):
                raise PackageError(f"Asset source size mismatch: {aid}/{source['path']}")
            actual.add(digest)
            source_files[(source["path"], digest)] = data
        approved = {str(x).lower() for x in approval.get("approved_file_hashes", [])}
        if not actual or approved != actual:
            raise PackageError(f"Human approval hashes differ from current files: {aid}")

        for record in item.get("files", []):
            key = (record["path"], record["sha256"].lower())
            if key not in source_files:
                raise PackageError(f"Release file is not in approved asset {aid}: {record['path']}")
            data = source_files[key]
            if record.get("size_bytes") is not None and record["size_bytes"] != len(data):
                raise PackageError(f"Release file size mismatch: {aid}/{record['path']}")
            name = f"assets/{aid}/{PurePosixPath(record['path']).as_posix()}"
            if name in archive_names:
                raise PackageError(f"Duplicate package path: {name}")
            archive_names.add(name)
            entries.append((name, data))
            inventory.append({
                "asset_id": aid, "asset_version": item["asset_version"],
                "source_path": record["path"], "package_path": name,
                "size_bytes": len(data), "sha256": key[1],
            })

    if not entries:
        raise PackageError("Refusing to create an empty release package")
    package_manifest = {
        "package_format": "monster-art-release-package-v1",
        "release": release,
        "files": sorted(inventory, key=lambda x: x["package_path"]),
    }
    manifest_bytes = (json.dumps(package_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    entries.append(("release-manifest.json", manifest_bytes))

    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise PackageError(f"Refusing to overwrite existing output: {output}")
    fd, temp_name = tempfile.mkstemp(prefix=f".{output.name}.", suffix=".tmp", dir=output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temp_name, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(entries, key=lambda x: x[0]):
                info = zipfile.ZipInfo(name, date_time=ZIP_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
        os.replace(temp_name, output)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise
    package = output.read_bytes()
    return {
        "release_id": release_id, "output": str(output),
        "size_bytes": len(package), "sha256": hashlib.sha256(package).hexdigest(),
        "file_count": len(inventory),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--release-id", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.root / "dist" / f"{args.release_id}.zip"
    try:
        print(json.dumps(build_package(args.root, args.release_id, output), ensure_ascii=False, indent=2))
        return 0
    except (PackageError, OSError, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
