from __future__ import annotations

import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from tests._support import ROOT


class EnvironmentDoctorTests(unittest.TestCase):
    def run_doctor(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_environment.py"), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_doctor_is_read_only_and_reports_full_auto_pdf_dependencies(self) -> None:
        result = self.run_doctor("--format", "all", "--json")
        self.assertIn(result.returncode, (0, 3), result.stderr)
        payload = json.loads(result.stdout)

        self.assertIn(payload["status"], ("ready", "needs_setup"))
        self.assertFalse(payload["network_requests"])
        self.assertFalse(payload["changes_made"])
        self.assertEqual(payload["format"], "all")

        checks = {item["id"]: item for item in payload["checks"]}
        self.assertTrue(checks["python"]["required"])
        self.assertTrue(checks["markitdown"]["required"])
        self.assertTrue(checks["pdftotext"]["required"])
        self.assertTrue(checks["mineru"]["required"])

    def test_docx_check_does_not_require_pdftotext(self) -> None:
        result = self.run_doctor("--format", "docx", "--json")
        self.assertIn(result.returncode, (0, 3), result.stderr)
        payload = json.loads(result.stdout)
        checks = {item["id"]: item for item in payload["checks"]}
        self.assertFalse(checks["pdftotext"]["required"])
        self.assertFalse(checks["pdftotext"]["blocking"])
        self.assertFalse(checks["mineru"]["required"])

    def test_human_output_gives_recheck_and_install_guidance(self) -> None:
        result = self.run_doctor("--format", "pdf")
        self.assertIn(result.returncode, (0, 3), result.stderr)
        corpus = result.stdout + result.stderr
        self.assertIn("check_environment.py --format pdf --engine auto", corpus)
        self.assertIn("references/dependencies.md", corpus)
        self.assertIn("MinerU", corpus)

    def test_forced_markitdown_does_not_require_mineru(self) -> None:
        result = self.run_doctor(
            "--format",
            "pdf",
            "--engine",
            "markitdown",
            "--json",
        )
        self.assertIn(result.returncode, (0, 3), result.stderr)
        checks = {item["id"]: item for item in json.loads(result.stdout)["checks"]}
        self.assertFalse(checks["mineru"]["required"])
        self.assertFalse(checks["pdftotext"]["required"])

    def test_windows_hints_do_not_assume_posix_commands(self) -> None:
        from md_import_skill.doctor import inspect_environment

        with patch("md_import_skill.doctor.sys.platform", "win32"):
            payload = inspect_environment(
                "all",
                engine="auto",
                which=lambda _name: None,
            )
        checks = {str(item["id"]): item for item in payload["checks"]}
        markitdown_hint = str(checks["markitdown"]["install_hint"])
        poppler_hint = str(checks["pdftotext"]["install_hint"])
        self.assertIn("py -m pip", markitdown_hint)
        self.assertNotIn("python3", markitdown_hint)
        self.assertIn("Windows", poppler_hint)
        self.assertIn("pdftotext.exe", poppler_hint)
        self.assertNotIn("brew", poppler_hint)
        self.assertNotIn("apt", poppler_hint)


if __name__ == "__main__":
    unittest.main()
