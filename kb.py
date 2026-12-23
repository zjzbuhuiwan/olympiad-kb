#!/usr/bin/env python3
"""Repository-root launcher: ``python3 kb.py <group> [args...]``."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from olympiad_kb.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
