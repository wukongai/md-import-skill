from __future__ import annotations

import json
import subprocess
import sys
import unittest

from tests._support import ROOT

IGNORED_PARTS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}


class ReleaseTests(unittest.TestCase):
    def test_version_metadata_is_consistent(self) -> None:
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertEqual(version, "0.1.0")
        self.assertIn(
            f'version = "{version}"',
            (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
        )
        self.assertIn(version, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn(
            version,
            (ROOT / "src/md_import_skill/__init__.py").read_text(encoding="utf-8"),
        )

    def test_license_notice_and_manifest_exist(self) -> None:
        self.assertIn("Apache License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
        self.assertIn("MarkItDown", notice)
        self.assertIn("Poppler", notice)
        self.assertIn("MinerU", notice)
        manifest = json.loads(
            (ROOT / "public-release-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["version"], "0.1.0")
        self.assertEqual(manifest["maturity"], "public-preview")
        self.assertEqual(manifest["license_approval"], "approved-for-public-release")
        self.assertEqual(manifest["remote_status"], "approved-public")
        self.assertEqual(
            manifest["release_status"], "public-preview-without-tag-or-release"
        )

    def test_ci_and_generated_documentation_assets_are_declared(self) -> None:
        self.assertTrue((ROOT / ".github/workflows/ci.yml").is_file())
        manifest = json.loads(
            (ROOT / "public-release-manifest.json").read_text(encoding="utf-8")
        )
        expected_assets = {
            "docs/images/md-import-cover.png",
            "docs/images/md-import-workflow.png",
            "docs/images/md-import-boundaries.png",
        }
        assets = manifest["binary_assets"]
        self.assertEqual({asset["path"] for asset in assets}, expected_assets)
        for asset in assets:
            with self.subTest(path=asset["path"]):
                self.assertEqual(asset["source"], "ai-router-generated")
                self.assertEqual(asset["license"], "Apache-2.0")
                self.assertEqual(asset["owner"], "public-release-owner")
                self.assertTrue((ROOT / asset["path"]).is_file())
                self.assertTrue((ROOT / asset["path"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_ci_has_a_windows_baseline_job(self) -> None:
        workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(
            encoding="utf-8"
        )
        required_fragments = (
            "windows-test:",
            "runs-on: windows-latest",
            'python-version: "3.12"',
            "npx --yes skills add",
            "test_real_docx_conversion",
        )
        for fragment in required_fragments:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, workflow)
        self.assertNotIn("Windows MinerU is verified", workflow)

    def test_manifest_is_default_deny_file_closure(self) -> None:
        manifest = json.loads(
            (ROOT / "public-release-manifest.json").read_text(encoding="utf-8")
        )
        entries = manifest["files"]
        listed = {entry["path"] for entry in entries}
        actual = {
            path.relative_to(ROOT).as_posix()
            for path in ROOT.rglob("*")
            if path.is_file()
            and not path.is_symlink()
            and not IGNORED_PARTS.intersection(path.relative_to(ROOT).parts)
            and path.suffix.lower() not in IGNORED_SUFFIXES
        }
        self.assertEqual(listed, actual)
        self.assertEqual(len(entries), len(listed))
        self.assertEqual(
            manifest["file_defaults"]["unlisted_policy"],
            "exclude-and-fail",
        )
        for entry in entries:
            with self.subTest(path=entry["path"]):
                self.assertIn("mode", entry)
                self.assertIn("capability", entry)
                self.assertTrue(entry["tests"])

    def test_release_verifier_is_deterministic(self) -> None:
        command = [sys.executable, "scripts/verify_release.py", "--json"]
        first = subprocess.run(
            command, cwd=ROOT, text=True, capture_output=True, check=False
        )
        second = subprocess.run(
            command, cwd=ROOT, text=True, capture_output=True, check=False
        )
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        payload_a = json.loads(first.stdout)
        payload_b = json.loads(second.stdout)
        self.assertEqual(payload_a["fingerprint"], payload_b["fingerprint"])
        self.assertGreater(payload_a["file_count"], 10)


if __name__ == "__main__":
    unittest.main()
