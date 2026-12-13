import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import yaml

from package_art_release import PackageError, build_package


class PackageReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for folder in ("schemas", "manifests", "assets"):
            (self.root / folder).mkdir()
        data = b"approved-art"
        (self.root / "assets" / "sample.bin").write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        self.asset = {
            "id": "MON-HUM-ARC-BLD-0001", "name": "Sample",
            "category": "architecture", "status": "approved", "asset_version": "1.0.0",
            "files": [{"role": "source", "path": "assets/sample.bin", "size_bytes": len(data), "sha256": digest}],
            "reviews": [
                {"review_type": "visual", "decision": "approved", "reviewer_type": "human", "reviewer_id": "visual-reviewer", "reviewed_at": "2026-12-13T10:00:00Z"},
                {"review_type": "technical", "decision": "approved", "reviewer_type": "human", "reviewer_id": "technical-reviewer", "reviewed_at": "2026-12-13T10:00:00Z"},
            ],
            "approval": {"actor_type": "human", "actor_id": "approver", "approved_at": "2026-12-13T10:00:00Z", "approved_asset_version": "1.0.0", "approved_file_hashes": [digest]},
        }
        self.release = {
            "release_id": "MON-ART-20261213-001", "version": "1.0.0", "status": "published",
            "published_at": "2026-12-13T11:00:00Z",
            "publisher": {"actor_type": "human", "actor_id": "publisher"},
            "assets": [{"asset_id": self.asset["id"], "asset_version": "1.0.0",
                        "files": [{"path": "assets/sample.bin", "sha256": digest, "size_bytes": len(data)}]}],
        }
        schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object"}
        for name in ("asset.schema.json", "release.schema.json"):
            (self.root / "schemas" / name).write_text(json.dumps(schema), encoding="utf-8")
        self.write_manifests()

    def write_manifests(self):
        (self.root / "manifests" / "assets.yaml").write_text(yaml.safe_dump({"assets": [self.asset]}), encoding="utf-8")
        (self.root / "manifests" / "releases.yaml").write_text(yaml.safe_dump({"releases": [self.release]}), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_builds_package_and_inventory(self):
        output = self.root / "out.zip"
        result = build_package(self.root, self.release["release_id"], output)
        self.assertEqual(result["file_count"], 1)
        with zipfile.ZipFile(output) as archive:
            manifest = json.loads(archive.read("release-manifest.json"))
            self.assertEqual(manifest["files"][0]["sha256"], self.asset["files"][0]["sha256"])

    def test_refuses_unpublished_release(self):
        self.release["status"] = "candidate"
        self.write_manifests()
        with self.assertRaisesRegex(PackageError, "already-published"):
            build_package(self.root, self.release["release_id"], self.root / "out.zip")

    def test_refuses_tampered_asset(self):
        (self.root / "assets" / "sample.bin").write_bytes(b"tampered")
        with self.assertRaisesRegex(PackageError, "SHA-256 mismatch|hashes differ"):
            build_package(self.root, self.release["release_id"], self.root / "out.zip")

    def test_refuses_overwrite(self):
        output = self.root / "out.zip"
        output.write_bytes(b"existing")
        with self.assertRaisesRegex(PackageError, "overwrite"):
            build_package(self.root, self.release["release_id"], output)


if __name__ == "__main__":
    unittest.main()
