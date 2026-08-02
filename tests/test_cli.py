from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests._support import parse_json_output, run_cli, write_docx, write_pdf


class CliTests(unittest.TestCase):
    def test_missing_default_output_returns_stable_configuration_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input.docx"
            source.write_bytes(b"docx")
            result = run_cli(
                str(source),
                "--vault-root",
                str(root),
                "--json",
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(parse_json_output(result)["code"], "CONFIG_REQUIRED")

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
    def test_real_text_pdf(self) -> None:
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

    @unittest.skipUnless(
        os.environ.get("MD_IMPORT_RUN_REAL_MINERU") == "1"
        and shutil.which("mineru")
        and shutil.which("pdftotext"),
        "set MD_IMPORT_RUN_REAL_MINERU=1 for the heavyweight local MinerU trial",
    )
    def test_real_low_text_pdf_uses_mineru(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            low_pdf = Path(__file__).parent / "fixtures" / "scanned-one-page.pdf"
            result = run_cli(
                str(low_pdf),
                "--output-dir",
                str(root / "low-out"),
                "--json",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = parse_json_output(result)
            self.assertEqual(payload["engine"], "mineru")
            body = Path(str(payload["output"])).read_text(encoding="utf-8")
            self.assertIn("MD Import scanned PDF acceptance test", body)


if __name__ == "__main__":
    unittest.main()
