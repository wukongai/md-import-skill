from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from md_import_skill.routing import (
    Engine,
    ImportFailure,
    SourceKind,
    choose_engine,
    probe_pdf_text,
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

    def test_low_text_pdf_routes_to_mineru(self) -> None:
        def runner(*args, **kwargs):
            return subprocess.CompletedProcess(args[0], 0, stdout="short", stderr="")

        decision = choose_engine(
            Path("scan.pdf"),
            SourceKind.PDF,
            requested=Engine.AUTO,
            runner=runner,
        )
        self.assertEqual(decision.engine, Engine.MINERU)
        self.assertEqual(decision.pdf_text_characters, 5)

    def test_pdf_text_probe_uses_first_five_pages_without_shell(self) -> None:
        calls: list[tuple[list[str], dict[str, object]]] = []

        def runner(args, **kwargs):
            calls.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, stdout="A" * 240, stderr="")

        count = probe_pdf_text(Path("report.pdf"), runner=runner)
        self.assertEqual(count, 240)
        self.assertEqual(calls[0][0][1:3], ["-l", "5"])
        self.assertEqual(calls[0][0][-1], "-")
        self.assertFalse(calls[0][1].get("shell", False))

    def test_text_pdf_routes_to_markitdown_and_override_skips_probe(self) -> None:
        calls: list[list[str]] = []

        def runner(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, 0, stdout="A" * 240, stderr="")

        automatic = choose_engine(
            Path("report.pdf"),
            SourceKind.PDF,
            requested=Engine.AUTO,
            runner=runner,
        )
        forced = choose_engine(
            Path("scan.pdf"),
            SourceKind.PDF,
            requested=Engine.MINERU,
            runner=runner,
        )
        self.assertEqual(automatic.engine, Engine.MARKITDOWN)
        self.assertEqual(forced.engine, Engine.MINERU)
        self.assertEqual(len(calls), 1)

    def test_docx_rejects_mineru_override(self) -> None:
        with self.assertRaises(ImportFailure) as raised:
            choose_engine(
                Path("notes.docx"),
                SourceKind.DOCX,
                requested=Engine.MINERU,
            )
        self.assertEqual(raised.exception.code, "UNSUPPORTED_ENGINE_FOR_FORMAT")


if __name__ == "__main__":
    unittest.main()
