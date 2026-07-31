"""Safe local conversion orchestration."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .frontmatter import render_document
from .routing import (
    CommandRunner,
    ImportFailure,
    SourceKind,
    ensure_pdf_has_text,
    route_source,
)


@dataclass(frozen=True)
class ConversionResult:
    source_type: str
    engine: str
    output: Path


def _safe_stem(value: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9._\-\u4e00-\u9fff]+", "-", value)
    normalized = normalized.strip(".-_")
    return normalized or "document"


def _remove_candidate_temp(path: Path | None) -> None:
    if path is None:
        return
    try:
        os.remove(path)
    except FileNotFoundError:
        return


def _run_markitdown(
    source: Path,
    raw_output: Path,
    *,
    runner: CommandRunner,
) -> None:
    try:
        process = runner(
            ["markitdown", str(source), "-o", str(raw_output)],
            text=True,
            capture_output=True,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise ImportFailure(
            "DEPENDENCY_MISSING",
            "Required command is not installed: markitdown",
            3,
        ) from exc
    except OSError as exc:
        raise ImportFailure(
            "DEPENDENCY_EXECUTION_FAILED",
            f"Could not execute markitdown: {exc}",
            3,
        ) from exc

    if process.returncode != 0:
        detail = (process.stderr or "").strip()
        raise ImportFailure(
            "CONVERSION_FAILED",
            f"markitdown failed with exit {process.returncode}: {detail}",
            5,
        )


def convert_document(
    source: str | Path,
    output_dir: str | Path,
    *,
    runner: CommandRunner = subprocess.run,
    date_prefix: str | None = None,
) -> ConversionResult:
    source_path = Path(source).expanduser()
    kind = route_source(source)
    if kind is SourceKind.PDF:
        ensure_pdf_has_text(source_path, runner=runner)

    output_root = Path(output_dir).expanduser()
    prefix = date_prefix or date.today().isoformat()
    final_output = output_root / f"{prefix}-{_safe_stem(source_path.stem)}.md"
    if final_output.exists():
        raise ImportFailure(
            "OUTPUT_EXISTS",
            f"Output already exists and will not be overwritten: {final_output}",
            6,
        )

    output_root.mkdir(parents=True, exist_ok=True)
    raw_output: Path | None = None
    final_temp: Path | None = None
    try:
        raw_handle = tempfile.NamedTemporaryFile(
            prefix=".md-import-raw-",
            suffix=".tmp",
            dir=output_root,
            delete=False,
        )
        raw_output = Path(raw_handle.name)
        raw_handle.close()
        _run_markitdown(source_path, raw_output, runner=runner)
        try:
            body = raw_output.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise ImportFailure(
                "OUTPUT_READ_FAILED",
                f"Could not read converter output: {exc}",
                5,
            ) from exc
        if not body.strip():
            raise ImportFailure(
                "EMPTY_OUTPUT",
                "Converter returned empty Markdown; no output was created.",
                5,
            )

        rendered = render_document(
            source=source_path,
            source_type=kind.value,
            engine="markitdown",
            body=body,
        )
        final_handle = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=".md-import-final-",
            suffix=".tmp",
            dir=output_root,
            delete=False,
        )
        final_temp = Path(final_handle.name)
        with final_handle:
            final_handle.write(rendered)
            final_handle.flush()
            os.fsync(final_handle.fileno())
        final_temp.replace(final_output)
        final_temp = None
    finally:
        _remove_candidate_temp(raw_output)
        _remove_candidate_temp(final_temp)

    return ConversionResult(
        source_type=kind.value,
        engine="markitdown",
        output=final_output,
    )
