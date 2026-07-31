from __future__ import annotations

import json
import subprocess
import sys
import unittest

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

    def test_doctor_is_read_only_and_reports_only_delivered_dependencies(self) -> None:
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
        self.assertNotIn("mineru", checks)

    def test_docx_check_does_not_require_pdftotext(self) -> None:
        result = self.run_doctor("--format", "docx", "--json")
        self.assertIn(result.returncode, (0, 3), result.stderr)
        payload = json.loads(result.stdout)
        checks = {item["id"]: item for item in payload["checks"]}
        self.assertFalse(checks["pdftotext"]["required"])
        self.assertFalse(checks["pdftotext"]["blocking"])

    def test_human_output_gives_recheck_and_install_guidance(self) -> None:
        result = self.run_doctor("--format", "pdf")
        self.assertIn(result.returncode, (0, 3), result.stderr)
        corpus = result.stdout + result.stderr
        self.assertIn("check_environment.py --format pdf", corpus)
        self.assertIn("references/dependencies.md", corpus)
        self.assertNotIn("MinerU", corpus)

if __name__ == "__main__":
    unittest.main()
