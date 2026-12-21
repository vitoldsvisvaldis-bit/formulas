#!/usr/bin/env python3
"""Small integration tests for the rebuildable Library Engine."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "app"))

from library import Library
from library.engine import LibraryIndex


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="server0001-library-test-") as tmp:
        base = Path(tmp)
        source = base / "source"
        source.mkdir()
        (source / "Pump-Commissioning.md").write_text(
            """---
title: Pump Commissioning
type: procedure
status: approved
tags:
  - cpbs
  - verification
---
# Pump Commissioning

Calibration requires a stable reference.

See [[Safety-Protocol|safety contract]].
""",
            encoding="utf-8",
        )
        (source / "Safety-Protocol.md").write_text(
            """---
title: Safety Protocol
type: protocol
status: approved
tags:
  - safety
---
# Safety Protocol

Interlock and isolation checks must be recorded.
""",
            encoding="utf-8",
        )
        ignored = source / "nested" / "TEMP"
        ignored.mkdir(parents=True)
        (ignored / "should-not-index.md").write_text(
            "# This document is excluded\nsecretword\n", encoding="utf-8"
        )

        config = base / "library.json"
        config.write_text(json.dumps({
            "sources": [{
                "id": "fixture",
                "role": "knowledge",
                "root": str(source),
            }],
            "excluded_relative_roots": ["TEMP", ".obsidian"],
        }), encoding="utf-8")

        library = Library(config)
        index = LibraryIndex(library, base / "index.sqlite3")

        first = index.rebuild()
        assert first["document_count"] == 2, first
        assert first["link_count"] == 1, first
        assert first["resolved_link_count"] == 1, first

        docs = index.list_documents()
        assert len(docs) == 2, docs

        guide = next(d for d in docs if d["path"] == "Pump-Commissioning.md")
        assert guide["title"] == "Pump Commissioning", guide
        assert guide["doc_type"] == "procedure", guide
        assert guide["status"] == "approved", guide
        assert {"cpbs", "verification"}.issubset(set(guide["tags"])), guide["tags"]

        hits = index.search("calibration")
        assert [d["path"] for d in hits] == ["Pump-Commissioning.md"], hits

        tag_hits = index.search("verification")
        assert any(d["path"] == "Pump-Commissioning.md" for d in tag_hits), tag_hits

        outbound = index.outgoing_links("fixture", "Pump-Commissioning.md")
        assert len(outbound) == 1, outbound
        assert outbound[0]["target_id"], outbound
        assert outbound[0]["target_path"] == "Safety-Protocol.md", outbound

        backlinks = index.backlinks("fixture", "Safety-Protocol.md")
        assert len(backlinks) == 1, backlinks
        assert backlinks[0]["path"] == "Pump-Commissioning.md", backlinks

        second = index.rebuild()
        assert second["document_count"] == 2, second
        assert len(index.list_documents()) == 2
        assert index.stats()["resolved_link_count"] == 1

        print("TEST: metadata parsing PASS")
        print("TEST: FTS/fallback search PASS")
        print("TEST: nested exclusions PASS")
        print("TEST: wikilink resolution PASS")
        print("TEST: backlinks PASS")
        print("TEST: repeat rebuild/idempotence PASS")
        print(f"FTS5_ENABLED: {index.fts_enabled}")
        print("LIBRARY ENGINE TESTS: PASS")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
