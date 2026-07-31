from __future__ import annotations

import re
import unittest
from pathlib import Path

from tests._support import ROOT


class CleanRoomTests(unittest.TestCase):
    def test_candidate_has_no_symlink_secret_cache_or_private_path(self) -> None:
        forbidden_names = {
            ".env",
            ".env.local",
            ".DS_Store",
            "__pycache__",
            ".pytest_cache",
        }
        forbidden_suffixes = {".pem", ".p12", ".pfx", ".key", ".cookie"}
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            self.assertFalse(path.is_symlink(), relative)
            self.assertNotIn(path.name, forbidden_names)
            self.assertNotIn(path.suffix.lower(), forbidden_suffixes)
            if path.is_file() and path.suffix.lower() in {
                ".md", ".py", ".yaml", ".yml", ".json", ".toml"
            }:
                text = path.read_text(encoding="utf-8")
                private_home_prefix = "/" + "Users/"
                self.assertNotIn(private_home_prefix, text, relative)

    def test_runtime_has_no_network_upload_delete_or_private_integrations(self) -> None:
        runtime = "\n".join(
            path.read_text(encoding="utf-8")
            for folder in ("src", "scripts")
            for path in (ROOT / folder).rglob("*.py")
        )
        forbidden = [
            r"\brequests\b",
            r"\burllib\b",
            r"\bsocket\b",
            r"\bossutil\b",
            r"\bfeishu\b",
            r"\bmedia[_ -]?manager\b",
            r"\bmineru\b",
            r"\.unlink\(",
            r"\brmtree\(",
            r"shell\s*=\s*True",
        ]
        for pattern in forbidden:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, runtime, re.IGNORECASE))

    def test_publication_assets_are_local_and_do_not_reference_private_sources(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        self.assertNotRegex(guide, re.compile(r"!\[[^\]]*\]\(https?://"))
        self.assertNotIn("/" + "Users/", guide)
        self.assertNotIn("file://", guide)


if __name__ == "__main__":
    unittest.main()
