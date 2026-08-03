from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from md_import_skill.config import (
    CONFIG_RELATIVE_PATH,
    configure_default_output,
    resolve_output_directory,
)
from md_import_skill.routing import ImportFailure


class ConfigurationTests(unittest.TestCase):
    def test_default_output_is_configured_once_and_reused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            vault = Path(folder)
            configured = configure_default_output(vault, "04 Inbox/转换")
            self.assertEqual(configured, (vault / "04 Inbox/转换").resolve())
            self.assertEqual(resolve_output_directory(None, vault), configured)
            payload = json.loads((vault / CONFIG_RELATIVE_PATH).read_text("utf-8"))
            self.assertEqual(payload["default_output_dir"], "04 Inbox/转换")

    def test_explicit_output_overrides_saved_default(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            vault = Path(folder)
            configure_default_output(vault, "04 Inbox/转换")
            self.assertEqual(
                resolve_output_directory("00 Inbox", vault),
                (vault / "00 Inbox").resolve(),
            )

    def test_missing_default_requires_one_time_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ImportFailure) as raised:
                resolve_output_directory(None, Path(folder))
            self.assertEqual(raised.exception.code, "CONFIG_REQUIRED")

    def test_default_cannot_escape_vault_or_use_absolute_path(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            vault = Path(folder)
            for value in (
                "../outside",
                "/tmp/outside",
                r"C:\outside",
                r"\\server\share",
                "",
            ):
                with self.subTest(value=value):
                    with self.assertRaises(ImportFailure) as raised:
                        configure_default_output(vault, value)
                    self.assertEqual(raised.exception.code, "INVALID_OUTPUT_DIRECTORY")


if __name__ == "__main__":
    unittest.main()
