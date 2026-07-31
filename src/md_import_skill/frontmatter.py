"""Render generic, path-safe Markdown frontmatter."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_document(
    *,
    source: Path,
    source_type: str,
    engine: str,
    body: str,
    created: datetime | None = None,
) -> str:
    cleaned = body.strip()
    if not cleaned:
        raise ValueError("Markdown body is empty")
    timestamp = created or datetime.now(timezone.utc).astimezone()
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("created must include timezone information")
    lines = [
        "---",
        f"source: {_yaml_string(source.name)}",
        f"source_type: {_yaml_string(source_type)}",
        f"engine: {_yaml_string(engine)}",
        f"created: {_yaml_string(timestamp.isoformat(timespec='seconds'))}",
        f"tags: [{_yaml_string('import')}, {_yaml_string(source_type)}]",
        "---",
        "",
        cleaned,
        "",
    ]
    return "\n".join(lines)
