from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

from tests._support import ROOT


RUNTIME_CACHE_PARTS = {"__pycache__", ".pytest_cache", ".ruff_cache"}


def tracked_candidate_paths() -> list[Path]:
    git_root_result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if git_root_result.returncode != 0:
        return []
    git_root = Path(git_root_result.stdout.strip()).resolve()
    try:
        candidate_prefix = ROOT.resolve().relative_to(git_root)
    except ValueError:
        return []
    tracked_result = subprocess.run(
        ["git", "ls-files", "-z", "--", candidate_prefix.as_posix()],
        cwd=git_root,
        capture_output=True,
        check=False,
    )
    if tracked_result.returncode != 0:
        return []
    tracked = []
    for raw_path in tracked_result.stdout.split(b"\0"):
        if not raw_path:
            continue
        repo_relative = Path(raw_path.decode("utf-8"))
        try:
            tracked.append(repo_relative.relative_to(candidate_prefix))
        except ValueError:
            continue
    return tracked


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
        for relative in tracked_candidate_paths():
            self.assertFalse(
                RUNTIME_CACHE_PARTS.intersection(relative.parts),
                f"tracked cache artifact: {relative}",
            )
            self.assertNotIn(relative.name, forbidden_names)
            self.assertNotIn(relative.suffix.lower(), forbidden_suffixes)
        for path in ROOT.rglob("*"):
            relative = path.relative_to(ROOT)
            if RUNTIME_CACHE_PARTS.intersection(relative.parts):
                continue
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
            r"\.unlink\(",
            r"\brmtree\(",
            r"shell\s*=\s*True",
        ]
        for pattern in forbidden:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, runtime, re.IGNORECASE))

        self.assertIn("mineru", runtime.lower())
        for private_pattern in (
            r"modelscope",
            r"my-mediacenter",
            r"oss_url",
            r"resource.?card",
        ):
            with self.subTest(private_pattern=private_pattern):
                self.assertIsNone(
                    re.search(private_pattern, runtime, re.IGNORECASE)
                )

    def test_publication_assets_are_local_and_do_not_reference_private_sources(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        self.assertNotRegex(guide, re.compile(r"!\[[^\]]*\]\(https?://"))
        self.assertNotIn("/" + "Users/", guide)
        self.assertNotIn("file://", guide)


if __name__ == "__main__":
    unittest.main()
