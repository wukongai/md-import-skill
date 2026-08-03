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
        markitdown = "python3 -m pip install 'markitdown[pdf,docx]'"
    elif sys.platform.startswith("linux"):
        poppler = "Install Poppler with your system package manager (for example: sudo apt install poppler-utils)."
        markitdown = "python3 -m pip install 'markitdown[pdf,docx]'"
    elif sys.platform == "win32":
        poppler = (
            "Install a trusted Windows Poppler distribution, then add its "
            "bin directory to PATH so pdftotext.exe is available."
        )
        markitdown = "py -m pip install \"markitdown[pdf,docx]\""
    else:
        poppler = "Install Poppler and make sure pdftotext is available on PATH."
        markitdown = "python -m pip install 'markitdown[pdf,docx]'"
    return {
        "python": "Install Python 3.10 or newer, then rerun this check.",
        "markitdown": markitdown,
        "pdftotext": poppler,
        "mineru": "Follow https://github.com/opendatalab/MinerU and install 'mineru[all]' in an isolated environment.",
    }


def inspect_environment(
    source_format: str,
    *,
    engine: str = "auto",
    which: Which = shutil.which,
) -> dict[str, object]:
    """Return diagnostics without installing packages, networking, or writing files."""

    hints = _install_hints()
    python_ready = sys.version_info >= (3, 10)
    needs_pdf = source_format in {"pdf", "all"}
    needs_docx = source_format in {"docx", "all"}
    needs_markitdown = needs_docx or (needs_pdf and engine in {"auto", "markitdown"})
    needs_pdftotext = needs_pdf and engine == "auto"
    needs_mineru = needs_pdf and engine in {"auto", "mineru"}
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
            "required": needs_markitdown,
            "installed": which("markitdown") is not None,
            "blocking": needs_markitdown and which("markitdown") is None,
            "path": which("markitdown"),
            "install_hint": hints["markitdown"],
            "note": "Fast converter for DOCX and text-layer PDFs.",
        },
        {
            "id": "pdftotext",
            "label": "Poppler pdftotext",
            "required": needs_pdftotext,
            "installed": which("pdftotext") is not None,
            "blocking": needs_pdftotext and which("pdftotext") is None,
            "path": which("pdftotext"),
            "install_hint": hints["pdftotext"],
            "note": "Required for automatic PDF engine routing.",
        },
        {
            "id": "mineru",
            "label": "MinerU",
            "required": needs_mineru,
            "installed": which("mineru") is not None,
            "blocking": needs_mineru and which("mineru") is None,
            "path": which("mineru"),
            "install_hint": hints["mineru"],
            "note": "Complex-layout and scanned-PDF conversion engine.",
        },
    ]
    ready = not any(bool(item["blocking"]) for item in checks)
    return {
        "status": "ready" if ready else "needs_setup",
        "format": source_format,
        "engine": engine,
        "network_requests": False,
        "changes_made": False,
        "checks": checks,
        "next_step": (
            "Configure the default output once, then run scripts/md_import.py."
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
                f"--format {payload['format']} --engine {payload['engine']}"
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
    parser.add_argument(
        "--engine",
        choices=("auto", "markitdown", "mineru"),
        default="auto",
        help="Dependency profile for PDF conversion",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    payload = inspect_environment(args.format, engine=args.engine)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_render_human(payload))
    return 0 if payload["status"] == "ready" else 3


if __name__ == "__main__":
    raise SystemExit(main())
