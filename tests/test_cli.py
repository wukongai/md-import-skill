from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests._support import parse_json_output, run_cli, write_docx, write_pdf


class CliTests(unittest.TestCase):
    def test_output_directory_is_required(self) -> None:
        result = run_cli("input.docx", "--json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--output-dir", result.stderr)

    def test_url_is_rejected_as_json_without_network(self) -> None:
        result = run_cli(
            "https://example.invalid/file.pdf",
            "--output-dir",
            "out",
            "--json",
        )
        self.assertEqual(result.returncode, 2)
        payload = parse_json_output(result)
        self.assertEqual(payload["code"], "NETWORK_INPUT_NOT_SUPPORTED")
        self.assertEqual(payload["status"], "error")

    @unittest.skipUnless(shutil.which("markitdown"), "markitdown is not installed")
    def test_real_docx_conversion(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = write_docx(root / "sample.docx", "Hello from DOCX")
            source_before = source.read_bytes()
            result = run_cli(
                str(source),
                "--output-dir",
                str(root / "out"),
                "--json",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            output = Path(str(payload["output"]))
            self.assertTrue(output.is_file())
            body = output.read_text(encoding="utf-8")
            self.assertIn("Hello from DOCX", body)
            self.assertNotIn(str(source), body)
            self.assertEqual(source.read_bytes(), source_before)

    @unittest.skipUnless(
        shutil.which("markitdown") and shutil.which("pdftotext"),
        "PDF dependencies are not installed",
    )
    def test_real_text_pdf_and_low_text_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            text_pdf = write_pdf(root / "text.pdf", "Readable text " * 35)
            success = run_cli(
                str(text_pdf),
                "--output-dir",
                str(root / "out"),
                "--json",
            )
            self.assertEqual(success.returncode, 0, success.stderr)
            self.assertTrue(Path(str(json.loads(success.stdout)["output"])).is_file())

            low_pdf = write_pdf(root / "scan.pdf", "tiny")
            failure = run_cli(
                str(low_pdf),
                "--output-dir",
                str(root / "low-out"),
                "--json",
            )
            self.assertEqual(failure.returncode, 4)
            self.assertEqual(
                parse_json_output(failure)["code"],
                "OCR_NOT_DELIVERED",
            )
            self.assertFalse(list((root / "low-out").glob("*.md")))


if __name__ == "__main__":
    unittest.main()
