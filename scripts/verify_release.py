#!/usr/bin/env python3
"""Verify candidate metadata and compute a deterministic source fingerprint."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORED_PARTS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
REQUIRED = {
    "SKILL.md",
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "LICENSE",
    "NOTICE",
    "VERSION",
    "pyproject.toml",
    "skill.contract.yaml",
    "public-release-manifest.json",
    "tests/self-test.json",
}


def included_files() -> list[Path]:
    return [
        path
        for path in sorted(ROOT.rglob("*"))
        if path.is_file()
        and not path.is_symlink()
        and not IGNORED_PARTS.intersection(path.relative_to(ROOT).parts)
        and path.suffix.lower() not in IGNORED_SUFFIXES
    ]


def fingerprint(files: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def verify() -> dict[str, object]:
    missing = sorted(name for name in REQUIRED if not (ROOT / name).is_file())
    symlinks = sorted(
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_symlink()
    )
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if not missing else ""
    manifest_path = ROOT / "public-release-manifest.json"
    manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.is_file()
        else {}
    )
    issues = []
    if missing:
        issues.append(f"missing files: {', '.join(missing)}")
    if symlinks:
        issues.append(f"symlinks are forbidden: {', '.join(symlinks)}")
    if manifest.get("version") != version:
        issues.append("manifest version does not match VERSION")
    files = included_files()
    return {
        "status": "pass" if not issues else "blocked",
        "version": version,
        "file_count": len(files),
        "fingerprint": fingerprint(files),
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    payload = verify()
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif payload["status"] == "pass":
        print(
            f"RELEASE_VERIFY_OK {payload['file_count']} files "
            f"{payload['fingerprint']}"
        )
    else:
        print("RELEASE_VERIFY_BLOCKED: " + "; ".join(payload["issues"]), file=sys.stderr)
    return 0 if payload["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
