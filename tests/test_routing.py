from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from md_import_skill.routing import (
    ImportFailure,
    SourceKind,
    ensure_pdf_has_text,
    route_source,
)


class RoutingTests(unittest.TestCase):
    def test_accepts_pdf_and_docx_case_insensitively(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            pdf = root / "REPORT.PDF"
            docx = root / "notes.docx"
            pdf.write_bytes(b"%PDF")
            docx.write_bytes(b"zip")
            self.assertEqual(route_source(pdf), SourceKind.PDF)
            self.assertEqual(route_source(docx), SourceKind.DOCX)

    def test_rejects_url_directory_missing_and_unsupported(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            unsupported = root / "slides.pptx"
            unsupported.write_text("x", encoding="utf-8")
            cases = [
                ("https://example.invalid/file.pdf", "NETWORK_INPUT_NOT_SUPPORTED"),
                (root, "SOURCE_NOT_FILE"),
                (root / "missing.pdf", "SOURCE_NOT_FOUND"),
                (unsupported, "UNSUPPORTED_FORMAT"),
            ]
            for source, code in cases:
                with self.subTest(source=source):
                    with self.assertRaises(ImportFailure) as raised:
                        route_source(source)
                    self.assertEqual(raised.exception.code, code)

    def test_low_text_pdf_stops_at_ocr_boundary(self) -> None:
        def runner(*args, **kwargs):
            return subprocess.CompletedProcess(args[0], 0, stdout="short", stderr="")

        with self.assertRaises(ImportFailure) as raised:
            ensure_pdf_has_text(Path("scan.pdf"), runner=runner)
        self.assertEqual(raised.exception.code, "OCR_NOT_DELIVERED")
        self.assertIn("200", raised.exception.message)

    def test_pdf_text_probe_uses_first_five_pages_without_shell(self) -> None:
        calls: list[tuple[list[str], dict[str, object]]] = []

        def runner(args, **kwargs):
            calls.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, stdout="A" * 240, stderr="")

        count = ensure_pdf_has_text(Path("report.pdf"), runner=runner)
        self.assertEqual(count, 240)
        self.assertEqual(calls[0][0][1:3], ["-l", "5"])
        self.assertEqual(calls[0][0][-1], "-")
        self.assertFalse(calls[0][1].get("shell", False))


if __name__ == "__main__":
    unittest.main()
