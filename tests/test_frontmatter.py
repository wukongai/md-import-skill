from __future__ import annotations

import unittest
from datetime import datetime, timezone
from pathlib import Path

from md_import_skill.frontmatter import render_document


class FrontmatterTests(unittest.TestCase):
    def test_uses_basename_and_timezone_aware_created(self) -> None:
        source = Path("/private/example/A report.docx")
        created = datetime(2026, 7, 31, 9, 30, tzinfo=timezone.utc)
        rendered = render_document(
            source=source,
            source_type="docx",
            engine="markitdown",
            body="# Report\n\nBody",
            created=created,
        )
        self.assertIn('source: "A report.docx"', rendered)
        self.assertIn('created: "2026-07-31T09:30:00+00:00"', rendered)
        self.assertNotIn(str(source), rendered)
        self.assertTrue(rendered.endswith("# Report\n\nBody\n"))

    def test_quotes_yaml_sensitive_filename(self) -> None:
        rendered = render_document(
            source=Path('a: "quoted".pdf'),
            source_type="pdf",
            engine="markitdown",
            body="content",
        )
        self.assertIn('source: "a: \\"quoted\\".pdf"', rendered)
        self.assertIn('tags: ["import", "pdf"]', rendered)

    def test_rejects_empty_body(self) -> None:
        with self.assertRaises(ValueError):
            render_document(
                source=Path("empty.docx"),
                source_type="docx",
                engine="markitdown",
                body=" \n",
            )


if __name__ == "__main__":
    unittest.main()
