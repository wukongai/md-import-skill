"""Input validation and deterministic PDF engine routing."""

from __future__ import annotations

import subprocess
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Callable, Sequence

CommandRunner = Callable[..., subprocess.CompletedProcess[str]]
PDF_TEXT_THRESHOLD = 200


class SourceKind(str, Enum):
    PDF = "pdf"
    DOCX = "docx"


class Engine(str, Enum):
    AUTO = "auto"
    MARKITDOWN = "markitdown"
    MINERU = "mineru"


@dataclass(frozen=True)
class RoutingDecision:
    engine: Engine
    pdf_text_characters: int | None = None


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


def probe_pdf_text(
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
    return text_count


def choose_engine(
    source: Path,
    kind: SourceKind,
    *,
    requested: Engine | str = Engine.AUTO,
    runner: CommandRunner = subprocess.run,
    threshold: int = PDF_TEXT_THRESHOLD,
) -> RoutingDecision:
    try:
        engine = requested if isinstance(requested, Engine) else Engine(requested)
    except ValueError as exc:
        raise ImportFailure(
            "INVALID_ENGINE",
            f"Engine must be one of: auto, markitdown, mineru; got {requested!r}",
            2,
        ) from exc

    if kind is SourceKind.DOCX:
        if engine is Engine.MINERU:
            raise ImportFailure(
                "UNSUPPORTED_ENGINE_FOR_FORMAT",
                "DOCX conversion uses MarkItDown; MinerU override is only supported for PDF.",
                2,
            )
        return RoutingDecision(Engine.MARKITDOWN)

    if engine is not Engine.AUTO:
        return RoutingDecision(engine)

    count = probe_pdf_text(source, runner=runner, threshold=threshold)
    selected = Engine.MINERU if count < threshold else Engine.MARKITDOWN
    return RoutingDecision(selected, pdf_text_characters=count)


# Compatibility alias for callers that only need the probe count.
ensure_pdf_has_text = probe_pdf_text
