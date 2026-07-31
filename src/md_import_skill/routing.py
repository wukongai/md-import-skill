"""Input routing and PDF text-layer checks."""

from __future__ import annotations

import subprocess
import re
from enum import Enum
from pathlib import Path
from typing import Callable, Sequence

CommandRunner = Callable[..., subprocess.CompletedProcess[str]]
PDF_TEXT_THRESHOLD = 200


class SourceKind(str, Enum):
    PDF = "pdf"
    DOCX = "docx"


class ImportFailure(RuntimeError):
    """A stable, user-facing failure with a machine-readable code."""

    def __init__(self, code: str, message: str, exit_code: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.exit_code = exit_code


def _looks_like_network_input(value: str) -> bool:
    return bool(re.match(r"^(?:https?|ftp)://", value, re.IGNORECASE))


def route_source(source: str | Path) -> SourceKind:
    raw = str(source)
    if _looks_like_network_input(raw):
        raise ImportFailure(
            "NETWORK_INPUT_NOT_SUPPORTED",
            "Only local files are supported; network input is not delivered.",
            2,
        )

    path = Path(source).expanduser()
    if not path.exists():
        raise ImportFailure("SOURCE_NOT_FOUND", f"Source does not exist: {path}", 2)
    if not path.is_file():
        raise ImportFailure("SOURCE_NOT_FILE", f"Source is not a file: {path}", 2)

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return SourceKind.PDF
    if suffix == ".docx":
        return SourceKind.DOCX
    raise ImportFailure(
        "UNSUPPORTED_FORMAT",
        f"Only local .pdf and .docx files are delivered; got: {suffix or '(none)'}",
        2,
    )


def _run_text_command(
    args: Sequence[str],
    *,
    runner: CommandRunner,
) -> subprocess.CompletedProcess[str]:
    try:
        return runner(
            list(args),
            text=True,
            capture_output=True,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise ImportFailure(
            "DEPENDENCY_MISSING",
            f"Required command is not installed: {args[0]}",
            3,
        ) from exc
    except OSError as exc:
        raise ImportFailure(
            "DEPENDENCY_EXECUTION_FAILED",
            f"Could not execute {args[0]}: {exc}",
            3,
        ) from exc


def ensure_pdf_has_text(
    source: Path,
    *,
    runner: CommandRunner = subprocess.run,
    threshold: int = PDF_TEXT_THRESHOLD,
) -> int:
    process = _run_text_command(
        ["pdftotext", "-l", "5", str(source), "-"],
        runner=runner,
    )
    if process.returncode != 0:
        detail = (process.stderr or "").strip()
        raise ImportFailure(
            "PDF_TEXT_PROBE_FAILED",
            f"pdftotext failed with exit {process.returncode}: {detail}",
            3,
        )
    text_count = len((process.stdout or "").strip())
    if text_count < threshold:
        raise ImportFailure(
            "OCR_NOT_DELIVERED",
            (
                f"PDF text probe found {text_count} characters; at least {threshold} "
                "are required. Scanned-PDF OCR is planned and not delivered."
            ),
            4,
        )
    return text_count
