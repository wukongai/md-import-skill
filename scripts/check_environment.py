#!/usr/bin/env python3
"""Portable wrapper for the read-only environment checker."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from md_import_skill.doctor import main


if __name__ == "__main__":
    raise SystemExit(main())
