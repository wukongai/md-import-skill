"""Command-line interface for the public candidate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import resolve_output_directory
from .conversion import convert_document
from .routing import Engine, ImportFailure


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="md-import",
        description="Automatically convert a local PDF or DOCX to Markdown.",
        allow_abbrev=False,
    )
    parser.add_argument("source", help="Local .pdf or .docx file")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Output directory; overrides the Vault-local saved default",
    )
    parser.add_argument(
        "--vault-root",
        type=Path,
        help="Vault root containing .md-import/config.json (default: current directory)",
    )
    parser.add_argument(
        "--engine",
        choices=tuple(engine.value for engine in Engine),
        default=Engine.AUTO.value,
        help="PDF engine override (default: automatic routing)",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    return parser


def _emit(payload: dict[str, object], *, as_json: bool, error: bool) -> None:
    stream = sys.stderr if error else sys.stdout
    if as_json:
        print(json.dumps(payload, ensure_ascii=False), file=stream)
        return
    if error:
        print(f"{payload['code']}: {payload['message']}", file=stream)
    else:
        print(payload["output"], file=stream)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        output_dir = resolve_output_directory(args.output_dir, args.vault_root)
        result = convert_document(
            args.source,
            output_dir,
            engine=args.engine,
        )
    except ImportFailure as exc:
        _emit(
            {
                "status": "error",
                "code": exc.code,
                "message": exc.message,
            },
            as_json=args.json,
            error=True,
        )
        return exc.exit_code

    _emit(
        {
            "status": "success",
            "code": "OK",
            "source_type": result.source_type,
            "engine": result.engine,
            "output": str(result.output),
            "assets": str(result.assets) if result.assets else None,
            "fallback_used": result.fallback_used,
        },
        as_json=args.json,
        error=False,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
