"""Vault-local configuration for a one-time default output directory."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath

from .routing import ImportFailure

CONFIG_RELATIVE_PATH = Path(".md-import") / "config.json"


def _vault_root(value: str | Path | None) -> Path:
    root = Path.cwd() if value is None else Path(value).expanduser()
    root = root.resolve()
    if not root.exists() or not root.is_dir():
        raise ImportFailure(
            "INVALID_VAULT_ROOT",
            f"Vault root must be an existing directory: {root}",
            2,
        )
    return root


def _validated_relative_directory(value: str | Path) -> Path:
    raw = str(value).strip()
    relative = Path(raw)
    windows_form = PureWindowsPath(raw)
    posix_form = PurePosixPath(raw)
    if (
        not raw
        or relative.is_absolute()
        or windows_form.is_absolute()
        or bool(windows_form.drive)
        or posix_form.is_absolute()
        or relative == Path(".")
    ):
        raise ImportFailure(
            "INVALID_OUTPUT_DIRECTORY",
            "Default output directory must be a non-empty Vault-relative path.",
            2,
        )
    if any(part in {"", ".", ".."} for part in relative.parts):
        raise ImportFailure(
            "INVALID_OUTPUT_DIRECTORY",
            "Default output directory cannot contain '.' or '..' segments.",
            2,
        )
    return relative


def configure_default_output(
    vault_root: str | Path,
    output_directory: str | Path,
) -> Path:
    """Persist a path-safe Vault-relative default without creating the output."""

    root = _vault_root(vault_root)
    relative = _validated_relative_directory(output_directory)
    destination = (root / relative).resolve()
    try:
        destination.relative_to(root)
    except ValueError as exc:
        raise ImportFailure(
            "INVALID_OUTPUT_DIRECTORY",
            "Default output directory must stay inside the Vault.",
            2,
        ) from exc

    config_path = root / CONFIG_RELATIVE_PATH
    config_path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        prefix=".config-",
        suffix=".tmp",
        dir=config_path.parent,
        delete=False,
    )
    candidate = Path(handle.name)
    try:
        with handle:
            json.dump(
                {
                    "schema_version": "1.0",
                    "default_output_dir": relative.as_posix(),
                },
                handle,
                ensure_ascii=False,
                indent=2,
            )
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        candidate.replace(config_path)
    finally:
        try:
            os.remove(candidate)
        except FileNotFoundError:
            pass
    return destination


def resolve_output_directory(
    explicit: str | Path | None,
    vault_root: str | Path | None = None,
) -> Path:
    """Resolve an explicit path or the one-time Vault-local default."""

    root = _vault_root(vault_root)
    if explicit is not None:
        path = Path(explicit).expanduser()
        return path.resolve() if path.is_absolute() else (root / path).resolve()

    config_path = root / CONFIG_RELATIVE_PATH
    if not config_path.is_file():
        raise ImportFailure(
            "CONFIG_REQUIRED",
            (
                "No default output directory is configured. Ask once, then run "
                "scripts/configure.py with a Vault-relative directory."
            ),
            2,
        )
    try:
        payload = json.loads(config_path.read_text(encoding="utf-8"))
        relative = _validated_relative_directory(payload["default_output_dir"])
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ImportFailure(
            "INVALID_CONFIG",
            f"Could not read {CONFIG_RELATIVE_PATH.as_posix()}: {exc}",
            2,
        ) from exc
    destination = (root / relative).resolve()
    try:
        destination.relative_to(root)
    except ValueError as exc:
        raise ImportFailure(
            "INVALID_CONFIG",
            "Configured output directory escapes the Vault.",
            2,
        ) from exc
    return destination
