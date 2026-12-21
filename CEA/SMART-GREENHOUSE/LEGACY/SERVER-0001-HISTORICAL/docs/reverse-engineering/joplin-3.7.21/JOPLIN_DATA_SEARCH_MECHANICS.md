# Joplin Data & Search Mechanics — Evidence Record

**Reference:** Joplin Desktop v3.7.21  
**Upstream commit:** `e41516e669efb693b009bedb21f3eb1fcbea4fc9`  
**Role:** Reference implementation / mechanism extraction  
**Status:** Partial source review; not a claim of complete reverse engineering.

## Mechanisms observed in the inspected source

- `BaseModel` and `BaseItem` provide shared data-model contracts and typed model identities.
- Core objects include notes, folders, resources, tags, note-tag relations, revisions and change records.
- `item_changes` tracks item-change events and their timestamps.
- `deleted_items` records deletion information used by synchronization flows.
- `revisions` stores revision identity, parent linkage, item identity, timestamps and field diffs.
- Historical migration code establishes `notes_normalized`, SQLite FTS tables and triggers that keep search-index rows aligned with normalized note content.
- `SearchEngine` selects between basic, FTS, non-Latin and optional semantic search paths.
- Search tests cover FTS synchronization, BM25 ordering, filters, accents, non-Latin scripts, special characters and indexing progress.
- Plugin-related code is separated into bridge, runner and platform implementation modules with integration tests.

## SERVER 0001 adaptation decision

Reuse as **behavioral reference**, not as a direct source-code copy:

1. Keep Markdown source documents authoritative; database rows are a derived, rebuildable index.
2. Parse metadata without mutating source files; surface invalid YAML instead of silently interpreting it as valid metadata.
3. Index titles, paths, roles, types, statuses, tags, headings and body text.
4. Resolve wikilinks only when the target is unambiguous; retain unresolved targets.
5. Expose backlinks and outgoing links as indexed relations.
6. Build the index in one database transaction so a failed rebuild does not replace the last committed snapshot.
7. Keep source provenance (`source`, `path`, source hash, timestamps) on every indexed document.

## Deliberately not adopted by this first component

- Joplin synchronization, encryption, cloud/server behavior and account-specific settings.
- Joplin's schema or migration sequence as the canonical SERVER 0001 schema.
- Direct reuse of Joplin implementation code.

## Implemented first slice

`app/library/engine.py` — SQLite index, FTS5 where available, safe fallback search, YAML metadata, wikilink resolution and backlinks.

`verification/library/test_engine.py` — isolated tests using temporary Markdown source files.

`run/library/index.sqlite3` — generated index output; not yet wired into the HTTP API.
