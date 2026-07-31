"""Read-only environment diagnostics for first-time users."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Callable

Which = Callable[[str], str | None]


def _install_hints() -> dict[str, str]:
    if sys.platform == "darwin":
        poppler = "brew install poppler"
    elif sys.platform.startswith("linux"):
        poppler = "Install Poppler with your system package manager (for example: sudo apt install poppler-utils)."
    else:
        poppler = "Install Poppler and make sure pdftotext is available on PATH."
    return {
        "python": "Install Python 3.10 or newer, then rerun this check.",
        "markitdown": "python3 -m pip install 'markitdown[pdf,docx]'",
        "pdftotext": poppler,
    }


def inspect_environment(
    source_format: str,
    *,
    which: Which = shutil.which,
) -> dict[str, object]:
    """Return diagnostics without installing packages, networking, or writing files."""

    hints = _install_hints()
    python_ready = sys.version_info >= (3, 10)
    needs_pdf = source_format in {"pdf", "all"}
    checks: list[dict[str, object]] = [
        {
            "id": "python",
            "label": "Python 3.10+",
            "required": True,
            "installed": python_ready,
            "blocking": not python_ready,
            "path": sys.executable,
            "install_hint": hints["python"],
            "note": "MD Import runtime requirement.",
        },
        {
            "id": "markitdown",
            "label": "MarkItDown",
            "required": True,
            "installed": which("markitdown") is not None,
            "blocking": which("markitdown") is None,
            "path": which("markitdown"),
            "install_hint": hints["markitdown"],
            "note": "Required for delivered DOCX and text-PDF conversion.",
        },
        {
            "id": "pdftotext",
            "label": "Poppler pdftotext",
            "required": needs_pdf,
            "installed": which("pdftotext") is not None,
            "blocking": needs_pdf and which("pdftotext") is None,
            "path": which("pdftotext"),
            "install_hint": hints["pdftotext"],
            "note": "Required only when PDF input must be checked for a text layer.",
        },
    ]
    ready = not any(bool(item["blocking"]) for item in checks)
    return {
        "status": "ready" if ready else "needs_setup",
        "format": source_format,
        "network_requests": False,
        "changes_made": False,
        "checks": checks,
        "next_step": (
            "Run scripts/md_import.py with an explicit --output-dir."
            if ready
            else "Follow references/dependencies.md, then rerun the same check."
        ),
    }


def _render_human(payload: dict[str, object]) -> str:
    status = str(payload["status"])
    lines = [
        (
            "MD_IMPORT_ENVIRONMENT_READY"
            if status == "ready"
            else "MD_IMPORT_ENVIRONMENT_NEEDS_SETUP"
        )
    ]
    for item in payload["checks"]:
        assert isinstance(item, dict)
        required = bool(item["required"])
        installed = bool(item["installed"])
        state = "PASS" if installed else ("MISSING" if required else "OPTIONAL")
        requirement = "required" if required else "optional"
        lines.append(f"[{state}] {item['label']} ({requirement})")
        if required and not installed:
            lines.append(f"  Install: {item['install_hint']}")
    lines.extend(
        [
            "Guide: references/dependencies.md",
            (
                "Recheck: python3 scripts/check_environment.py "
                f"--format {payload['format']}"
            ),
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check MD Import dependencies without changing the machine.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--format",
        choices=("docx", "pdf", "all"),
        default="all",
        help="Dependency set to check",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    payload = inspect_environment(args.format)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_render_human(payload))
    return 0 if payload["status"] == "ready" else 3


if __name__ == "__main__":
    raise SystemExit(main())
