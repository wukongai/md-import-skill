#!/usr/bin/env python3
"""Configure the one-time Vault-local default output directory."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from md_import_skill.config import configure_default_output
from md_import_skill.routing import ImportFailure


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Save MD Import's default output directory inside this Vault.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "default_output_dir",
        help="Vault-relative directory, for example: 04 Inbox/转换",
    )
    parser.add_argument(
        "--vault-root",
        type=Path,
        default=Path.cwd(),
        help="Vault root (default: current directory)",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        resolved = configure_default_output(
            args.vault_root,
            args.default_output_dir,
        )
    except ImportFailure as exc:
        payload = {"status": "error", "code": exc.code, "message": exc.message}
        if args.json:
            print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)
        else:
            print(f"{exc.code}: {exc.message}", file=sys.stderr)
        return exc.exit_code

    payload = {
        "status": "success",
        "code": "OK",
        "default_output_dir": str(resolved),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(resolved)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
