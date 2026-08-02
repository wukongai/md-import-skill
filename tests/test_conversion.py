from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from md_import_skill.conversion import convert_document
from md_import_skill.routing import Engine, ImportFailure


class ConversionTests(unittest.TestCase):
    def test_docx_conversion_is_atomic_and_uses_argument_list(self) -> None:
        calls: list[tuple[list[str], dict[str, object]]] = []

        def runner(args, **kwargs):
            calls.append((args, kwargs))
            output = Path(args[args.index("-o") + 1])
            output.write_text("# Converted\n", encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input.docx"
            source.write_bytes(b"docx")
            source_before = source.read_bytes()
            result = convert_document(source, root / "out", runner=runner)
            self.assertTrue(result.output.is_file())
            self.assertIn("# Converted", result.output.read_text(encoding="utf-8"))
            self.assertEqual(source.read_bytes(), source_before)
            self.assertEqual(calls[0][0][0], "markitdown")
            self.assertFalse(calls[0][1].get("shell", False))
            self.assertFalse(list((root / "out").glob("*.tmp")))

    def test_pdf_probes_before_conversion(self) -> None:
        calls: list[list[str]] = []

        def runner(args, **kwargs):
            calls.append(args)
            if args[0] == "pdftotext":
                return subprocess.CompletedProcess(args, 0, stdout="T" * 250, stderr="")
            output = Path(args[args.index("-o") + 1])
            output.write_text("PDF body " * 20, encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "paper.pdf"
            source.write_bytes(b"%PDF")
            convert_document(source, root / "out", runner=runner)
            self.assertEqual([call[0] for call in calls], ["pdftotext", "markitdown"])

    def test_low_text_pdf_uses_mineru_and_preserves_local_images(self) -> None:
        calls: list[list[str]] = []

        def runner(args, **kwargs):
            calls.append(args)
            if args[0] == "pdftotext":
                return subprocess.CompletedProcess(args, 0, stdout="scan", stderr="")
            mineru_root = Path(args[args.index("-o") + 1])
            generated = mineru_root / "paper" / "auto"
            (generated / "images").mkdir(parents=True)
            (generated / "images" / "figure.jpg").write_bytes(b"image")
            (generated / "paper.md").write_text(
                "# OCR result\n\n![](images/figure.jpg)\n",
                encoding="utf-8",
            )
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "paper.pdf"
            source.write_bytes(b"%PDF")
            result = convert_document(
                source,
                root / "out",
                runner=runner,
                date_prefix="2026-08-03",
            )
            self.assertEqual(result.engine, "mineru")
            self.assertEqual([call[0] for call in calls], ["pdftotext", "mineru"])
            self.assertIn("-b", calls[1])
            self.assertEqual(calls[1][calls[1].index("-b") + 1], "pipeline")
            body = result.output.read_text(encoding="utf-8")
            self.assertIn("2026-08-03-paper.assets/figure.jpg", body)
            self.assertEqual(
                (root / "out" / "2026-08-03-paper.assets" / "figure.jpg").read_bytes(),
                b"image",
            )

    def test_short_markitdown_pdf_falls_back_to_mineru(self) -> None:
        calls: list[list[str]] = []

        def runner(args, **kwargs):
            calls.append(args)
            if args[0] == "pdftotext":
                return subprocess.CompletedProcess(args, 0, stdout="T" * 250, stderr="")
            if args[0] == "markitdown":
                Path(args[args.index("-o") + 1]).write_text("tiny", encoding="utf-8")
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
            mineru_root = Path(args[args.index("-o") + 1])
            generated = mineru_root / "paper" / "auto"
            generated.mkdir(parents=True)
            (generated / "paper.md").write_text("# Recovered by MinerU\n", encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "paper.pdf"
            source.write_bytes(b"%PDF")
            result = convert_document(source, root / "out", runner=runner)
            self.assertEqual(result.engine, "mineru")
            self.assertTrue(result.fallback_used)
            self.assertEqual(
                [call[0] for call in calls],
                ["pdftotext", "markitdown", "mineru"],
            )

    def test_explicit_engine_override_skips_pdf_probe(self) -> None:
        calls: list[list[str]] = []

        def runner(args, **kwargs):
            calls.append(args)
            mineru_root = Path(args[args.index("-o") + 1])
            generated = mineru_root / "paper" / "auto"
            generated.mkdir(parents=True)
            (generated / "paper.md").write_text("# Forced\n", encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "paper.pdf"
            source.write_bytes(b"%PDF")
            result = convert_document(
                source,
                root / "out",
                engine=Engine.MINERU,
                runner=runner,
            )
            self.assertEqual(result.engine, "mineru")
            self.assertEqual([call[0] for call in calls], ["mineru"])

    def test_missing_mineru_fails_without_partial_output(self) -> None:
        def runner(args, **kwargs):
            if args[0] == "pdftotext":
                return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
            raise FileNotFoundError("mineru")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "paper.pdf"
            source.write_bytes(b"%PDF")
            with self.assertRaises(ImportFailure) as raised:
                convert_document(source, root / "out", runner=runner)
            self.assertEqual(raised.exception.code, "DEPENDENCY_MISSING")
            self.assertFalse(list((root / "out").glob("*.md")))

    def test_existing_output_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input.docx"
            source.write_bytes(b"docx")
            output = root / "out" / "2026-07-31-input.md"
            output.parent.mkdir()
            output.write_text("keep", encoding="utf-8")
            with self.assertRaises(ImportFailure) as raised:
                convert_document(
                    source,
                    output.parent,
                    date_prefix="2026-07-31",
                )
            self.assertEqual(raised.exception.code, "OUTPUT_EXISTS")
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")

    def test_failed_or_empty_conversion_leaves_no_markdown(self) -> None:
        for returncode, markdown, expected in [
            (7, "partial", "CONVERSION_FAILED"),
            (0, "  \n", "EMPTY_OUTPUT"),
        ]:
            with self.subTest(expected=expected):
                def runner(args, **kwargs):
                    output = Path(args[args.index("-o") + 1])
                    output.write_text(markdown, encoding="utf-8")
                    return subprocess.CompletedProcess(
                        args, returncode, stdout="", stderr="converter error"
                    )

                with tempfile.TemporaryDirectory() as folder:
                    root = Path(folder)
                    source = root / "input.docx"
                    source.write_bytes(b"docx")
                    with self.assertRaises(ImportFailure) as raised:
                        convert_document(
                            source,
                            root / "out",
                            runner=runner,
                            date_prefix="2026-07-31",
                        )
                    self.assertEqual(raised.exception.code, expected)
                    self.assertFalse(list((root / "out").glob("*.md")))
                    self.assertFalse(list((root / "out").glob("*.tmp")))


if __name__ == "__main__":
    unittest.main()
