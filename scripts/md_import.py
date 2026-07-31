#!/usr/bin/env python3
"""Portable source-tree entry point."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from md_import_skill.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
