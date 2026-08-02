"""Safe local conversion orchestration."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .frontmatter import render_document
from .routing import (
    CommandRunner,
    Engine,
    ImportFailure,
    SourceKind,
    choose_engine,
    route_source,
)

MARKITDOWN_PDF_FALLBACK_BYTES = 100


@dataclass(frozen=True)
class ConversionResult:
    source_type: str
    engine: str
    output: Path
    assets: Path | None = None
    fallback_used: bool = False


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


def _run_mineru(
    source: Path,
    mineru_output: Path,
    *,
    runner: CommandRunner,
) -> None:
    try:
        process = runner(
            [
                "mineru",
                "-p",
                str(source),
                "-o",
                str(mineru_output),
                "-b",
                "pipeline",
            ],
            text=True,
            capture_output=True,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise ImportFailure(
            "DEPENDENCY_MISSING",
            "Required command is not installed: mineru",
            3,
        ) from exc
    except OSError as exc:
        raise ImportFailure(
            "DEPENDENCY_EXECUTION_FAILED",
            f"Could not execute mineru: {exc}",
            3,
        ) from exc
    if process.returncode != 0:
        detail = (process.stderr or "").strip()
        raise ImportFailure(
            "CONVERSION_FAILED",
            f"mineru failed with exit {process.returncode}: {detail}",
            5,
        )


def _find_mineru_markdown(root: Path, source_stem: str) -> Path:
    candidates = sorted(root.rglob("*.md"))
    if not candidates:
        raise ImportFailure(
            "MINERU_OUTPUT_NOT_FOUND",
            "MinerU completed but did not produce a Markdown file.",
            5,
        )
    exact = [path for path in candidates if path.stem == source_stem]
    if len(exact) == 1:
        return exact[0]
    if len(candidates) == 1:
        return candidates[0]
    raise ImportFailure(
        "MINERU_OUTPUT_AMBIGUOUS",
        "MinerU produced multiple Markdown files and the primary result is ambiguous.",
        5,
    )


def _rewrite_mineru_image_links(body: str, asset_directory_name: str) -> str:
    body = re.sub(
        r"(?P<prefix>!?\[[^\]]*\]\()images/",
        rf"\g<prefix>{asset_directory_name}/",
        body,
    )
    return re.sub(
        r'(?P<prefix><img\b[^>]*\bsrc=["\'])images/',
        rf"\g<prefix>{asset_directory_name}/",
        body,
        flags=re.IGNORECASE,
    )


def convert_document(
    source: str | Path,
    output_dir: str | Path,
    *,
    engine: Engine | str = Engine.AUTO,
    runner: CommandRunner = subprocess.run,
    date_prefix: str | None = None,
) -> ConversionResult:
    source_path = Path(source).expanduser()
    kind = route_source(source)
    decision = choose_engine(source_path, kind, requested=engine, runner=runner)

    output_root = Path(output_dir).expanduser()
    prefix = date_prefix or date.today().isoformat()
    final_output = output_root / f"{prefix}-{_safe_stem(source_path.stem)}.md"
    final_assets = output_root / f"{prefix}-{_safe_stem(source_path.stem)}.assets"
    if final_output.exists():
        raise ImportFailure(
            "OUTPUT_EXISTS",
            f"Output already exists and will not be overwritten: {final_output}",
            6,
        )
    if final_assets.exists():
        raise ImportFailure(
            "OUTPUT_EXISTS",
            f"Asset directory already exists and will not be overwritten: {final_assets}",
            6,
        )

    output_root.mkdir(parents=True, exist_ok=True)
    raw_output: Path | None = None
    final_temp: Path | None = None
    selected_engine = decision.engine
    fallback_used = False
    published_assets: Path | None = None
    try:
        with tempfile.TemporaryDirectory(
            prefix=".md-import-work-",
            dir=output_root,
        ) as work_folder:
            work_root = Path(work_folder)
            assets_candidate: Path | None = None

            if selected_engine is Engine.MARKITDOWN:
                raw_output = work_root / "markitdown.md"
                _run_markitdown(source_path, raw_output, runner=runner)
                try:
                    body = raw_output.read_text(encoding="utf-8")
                except (OSError, UnicodeError) as exc:
                    raise ImportFailure(
                        "OUTPUT_READ_FAILED",
                        f"Could not read converter output: {exc}",
                        5,
                    ) from exc
                if (
                    kind is SourceKind.PDF
                    and len(body.encode("utf-8")) < MARKITDOWN_PDF_FALLBACK_BYTES
                ):
                    selected_engine = Engine.MINERU
                    fallback_used = True

            if selected_engine is Engine.MINERU:
                mineru_root = work_root / "mineru"
                mineru_root.mkdir()
                _run_mineru(source_path, mineru_root, runner=runner)
                mineru_markdown = _find_mineru_markdown(
                    mineru_root,
                    source_path.stem,
                )
                try:
                    body = mineru_markdown.read_text(encoding="utf-8")
                except (OSError, UnicodeError) as exc:
                    raise ImportFailure(
                        "OUTPUT_READ_FAILED",
                        f"Could not read MinerU output: {exc}",
                        5,
                    ) from exc
                images = mineru_markdown.parent / "images"
                if images.is_dir():
                    assets_candidate = work_root / final_assets.name
                    shutil.copytree(images, assets_candidate)
                    body = _rewrite_mineru_image_links(body, final_assets.name)

            if not body.strip():
                raise ImportFailure(
                    "EMPTY_OUTPUT",
                    "Converter returned empty Markdown; no output was created.",
                    5,
                )

            rendered = render_document(
                source=source_path,
                source_type=kind.value,
                engine=selected_engine.value,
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

            if assets_candidate is not None:
                assets_candidate.replace(final_assets)
                published_assets = final_assets
            try:
                final_temp.replace(final_output)
                final_temp = None
            except OSError:
                if published_assets is not None:
                    published_assets.replace(assets_candidate)
                    published_assets = None
                raise
    finally:
        _remove_candidate_temp(raw_output)
        _remove_candidate_temp(final_temp)

    return ConversionResult(
        source_type=kind.value,
        engine=selected_engine.value,
        output=final_output,
        assets=published_assets,
        fallback_used=fallback_used,
    )
