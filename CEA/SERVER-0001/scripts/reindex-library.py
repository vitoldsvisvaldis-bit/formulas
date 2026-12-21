#!/usr/bin/env python3
"""Rebuild the SERVER 0001 derived Markdown search index."""
from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from library import Library
from library.engine import LibraryIndex

def main() -> int:
    library = Library(PROJECT_ROOT / "config" / "library.json")
    index = LibraryIndex(library, PROJECT_ROOT / "run" / "library" / "index.sqlite3")
    result = index.rebuild()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "ok" else 1

if __name__ == "__main__":
    raise SystemExit(main())
