"""SQLite-backed, rebuildable index for SERVER 0001's Markdown library.

The configured source documents remain authoritative. This database is a
derived index and can be rebuilt without modifying source files.
Joplin v3.7.21 is recorded as a behavioral reference, not imported runtime
code.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path, PurePosixPath
from typing import Any

try:
    import yaml
except ImportError:  # Keep the index usable if PyYAML is absent.
    yaml = None

FRONTMATTER_RE = re.compile(
    r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)",
    re.DOTALL,
)
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
WIKILINK_RE = re.compile(r"\[\[([^\]\r\n]+)\]\]")
TAG_RE = re.compile(r"(?<![\w/])#([\w][\w/-]*)", re.UNICODE)


def _text(value: Any) -> str:
    if value is None or isinstance(value, (dict, list, tuple)):
        return ""
    return str(value).strip()


def _frontmatter(content: str) -> tuple[dict[str, Any], str, str]:
    """Parse YAML frontmatter without losing the document on malformed YAML."""
    match = FRONTMATTER_RE.match(content)
    if not match:
        return {}, content, ""

    raw = match.group(1)
    body = content[match.end():]

    if yaml is not None:
        try:
            parsed = yaml.safe_load(raw)
            if parsed is None:
                return {}, body, ""
            if isinstance(parsed, dict):
                return parsed, body, ""
            return {}, body, "YAML frontmatter must be a mapping"
        except Exception as exc:
            return {}, body, f"{type(exc).__name__}: {exc}"

    # Minimal fallback for simple scalar frontmatter.
    result: dict[str, Any] = {}
    active_list: str | None = None
    for line in raw.splitlines():
        if line.startswith((" ", "\t")) and line.lstrip().startswith("- "):
            if active_list:
                result.setdefault(active_list, []).append(
                    line.lstrip()[2:].strip().strip("'\"")
                )
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not match:
            active_list = None
            continue
        key, value = match.groups()
        value = value.strip()
        if not value:
            result[key] = []
            active_list = key
        else:
            active_list = None
            result[key] = value.strip("'\"")
    return result, body, "PyYAML unavailable; fallback parser used"


def _tags(metadata: dict[str, Any], body: str) -> list[str]:
    declared = metadata.get("tags", [])
    if isinstance(declared, str):
        declared = declared.split(",") if "," in declared else [declared]
    elif not isinstance(declared, (list, tuple, set)):
        declared = []

    values = set()
    for tag in declared:
        tag = _text(tag).lstrip("#").strip()
        if tag:
            values.add(tag)

    for tag in TAG_RE.findall(body):
        if tag:
            values.add(tag)

    return sorted(values, key=str.casefold)


def _links(body: str) -> list[dict[str, str]]:
    result = []
    seen = set()

    for match in WIKILINK_RE.finditer(body):
        raw = match.group(1).strip()
        pieces = raw.split("|", 1)
        destination = pieces[0].strip()
        alias = pieces[1].strip() if len(pieces) == 2 else ""

        if not destination:
            continue

        item = (raw, destination, alias)
        if item in seen:
            continue
        seen.add(item)
        result.append({
            "raw": raw,
            "destination": destination,
            "alias": alias,
            "normalized": _normalize_target(destination),
        })

    return result


def _normalize_target(value: str) -> str:
    value = value.strip().replace("\\", "/").split("#", 1)[0].strip()
    while value.startswith("./"):
        value = value[2:]
    if value.lower().endswith(".md"):
        value = value[:-3]
    value = re.sub(r"/+", "/", value).strip("/")
    return value.casefold()


def _json_load(value: str, default: Any) -> Any:
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default


class LibraryIndex:
    SCHEMA_VERSION = 1

    def __init__(self, library: Any, db_path: Path):
        self.library = library
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.fts_enabled = False
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA busy_timeout = 10000")
        return db

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS library_documents (
                    id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    role TEXT NOT NULL,
                    path TEXT NOT NULL,
                    title TEXT NOT NULL,
                    doc_type TEXT,
                    status TEXT,
                    tags_json TEXT NOT NULL,
                    headings_json TEXT NOT NULL,
                    wiki_links_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    metadata_error TEXT NOT NULL DEFAULT '',
                    content TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    modified_ns INTEGER NOT NULL,
                    indexed_ns INTEGER NOT NULL,
                    UNIQUE(source, path)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS library_links (
                    source_document_id TEXT NOT NULL,
                    target_raw TEXT NOT NULL,
                    target_normalized TEXT NOT NULL,
                    alias TEXT NOT NULL DEFAULT '',
                    target_document_id TEXT,
                    PRIMARY KEY(source_document_id, target_raw, alias),
                    FOREIGN KEY(source_document_id)
                        REFERENCES library_documents(id) ON DELETE CASCADE,
                    FOREIGN KEY(target_document_id)
                        REFERENCES library_documents(id) ON DELETE SET NULL
                )
            """)
            db.execute("""
                CREATE INDEX IF NOT EXISTS library_links_target
                ON library_links(target_document_id)
            """)
            db.execute("""
                CREATE INDEX IF NOT EXISTS library_documents_source_path
                ON library_documents(source, path)
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS library_index_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

            try:
                db.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS library_fts USING fts5(
                        document_id UNINDEXED,
                        title, path, role, doc_type, status, tags, headings, content,
                        tokenize='unicode61 remove_diacritics 2'
                    )
                """)
                self.fts_enabled = True
            except sqlite3.OperationalError:
                # Search remains available through a slower LIKE-based fallback.
                self.fts_enabled = False

            db.execute(f"PRAGMA user_version = {self.SCHEMA_VERSION}")

    @staticmethod
    def _prepare_document(doc: Any, content: str, indexed_ns: int) -> dict[str, Any]:
        metadata, body, metadata_error = _frontmatter(content)
        title = (
            _text(metadata.get("title"))
            or _text(metadata.get("name"))
            or _text(getattr(doc, "title", ""))
            or PurePosixPath(doc.path).stem
        )
        doc_type = (
            _text(metadata.get("type"))
            or _text(metadata.get("doc_type"))
            or _text(getattr(doc, "doc_type", None))
        ) or None
        status = (
            _text(metadata.get("status"))
            or _text(getattr(doc, "status", None))
        ) or None

        headings = [
            m.group(1).strip()
            for line in body.splitlines()
            if (m := HEADING_RE.match(line))
        ]
        links = _links(body)
        tags = _tags(metadata, body)
        raw_hash = getattr(doc, "sha256", "") or hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

        try:
            modified_ns = int(getattr(doc, "modified_ns", 0) or 0)
        except (ValueError, TypeError):
            modified_ns = 0

        return {
            "id": str(doc.id),
            "source": str(doc.source),
            "role": str(doc.role),
            "path": str(doc.path),
            "title": title,
            "doc_type": doc_type,
            "status": status,
            "tags": tags,
            "headings": headings,
            "links": links,
            "wiki_links": [item["raw"] for item in links],
            "metadata": metadata,
            "metadata_error": metadata_error,
            "content": content,
            "body": body,
            "sha256": str(raw_hash),
            "size_bytes": int(getattr(doc, "size_bytes", len(content.encode("utf-8")))),
            "modified_ns": modified_ns,
            "indexed_ns": indexed_ns,
        }

    def _visible_documents(self) -> list[Any]:
        excluded = set(getattr(self.library, "excluded_roots", ()))
        docs = self.library.scan()

        # The original scanner checks exclusions at the root level.
        # Apply the policy to every relative path component as well.
        visible = []
        for doc in docs:
            parts = PurePosixPath(doc.path).parts
            if any(part in excluded for part in parts):
                continue
            visible.append(doc)
        return visible

    @staticmethod
    def _resolve_link(
        source: str,
        target_normalized: str,
        source_paths: dict[tuple[str, str], list[str]],
        source_names: dict[tuple[str, str], list[str]],
        global_names: dict[str, list[str]],
        raw_target: str,
    ) -> str | None:
        if not target_normalized:
            return None

        if "/" in target_normalized:
            candidates = source_paths.get((source, target_normalized), [])
        else:
            candidates = source_names.get((source, target_normalized), [])

        candidates = list(dict.fromkeys(candidates))
        if len(candidates) == 1:
            return candidates[0]
        if candidates:
            return None

        # A cross-source link is resolved only when its target is unambiguous.
        candidates = list(dict.fromkeys(global_names.get(target_normalized, [])))
        return candidates[0] if len(candidates) == 1 else None

    def rebuild(self) -> dict[str, Any]:
        """Build a fresh snapshot, then atomically replace the previous index."""
        indexed_ns = time.time_ns()
        documents = []

        for doc in self._visible_documents():
            content = self.library.read(doc.source, doc.path)
            documents.append(self._prepare_document(doc, content, indexed_ns))

        source_paths: dict[tuple[str, str], list[str]] = {}
        source_names: dict[tuple[str, str], list[str]] = {}
        global_names: dict[str, list[str]] = {}

        def add(mapping: dict, key: Any, item_id: str) -> None:
            mapping.setdefault(key, []).append(item_id)

        for doc in documents:
            path_key = _normalize_target(doc["path"])
            stem_key = _normalize_target(PurePosixPath(doc["path"]).stem)
            title_key = _normalize_target(doc["title"])

            add(source_paths, (doc["source"], path_key), doc["id"])
            add(source_names, (doc["source"], stem_key), doc["id"])
            add(source_names, (doc["source"], title_key), doc["id"])
            add(global_names, stem_key, doc["id"])
            add(global_names, title_key, doc["id"])

        resolved_count = 0
        link_count = sum(len(doc["links"]) for doc in documents)

        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("DELETE FROM library_links")
                if self.fts_enabled:
                    db.execute("DELETE FROM library_fts")
                db.execute("DELETE FROM library_documents")

                for doc in documents:
                    db.execute("""
                        INSERT INTO library_documents (
                            id, source, role, path, title, doc_type, status,
                            tags_json, headings_json, wiki_links_json, metadata_json,
                            metadata_error, content, sha256, size_bytes,
                            modified_ns, indexed_ns
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        doc["id"], doc["source"], doc["role"], doc["path"],
                        doc["title"], doc["doc_type"], doc["status"],
                        json.dumps(doc["tags"], ensure_ascii=False),
                        json.dumps(doc["headings"], ensure_ascii=False),
                        json.dumps(doc["wiki_links"], ensure_ascii=False),
                        json.dumps(doc["metadata"], ensure_ascii=False, default=str),
                        doc["metadata_error"], doc["content"], doc["sha256"],
                        doc["size_bytes"], doc["modified_ns"], doc["indexed_ns"],
                    ))

                    if self.fts_enabled:
                        db.execute("""
                            INSERT INTO library_fts (
                                document_id, title, path, role, doc_type,
                                status, tags, headings, content
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            doc["id"], doc["title"], doc["path"], doc["role"],
                            doc["doc_type"] or "", doc["status"] or "",
                            " ".join(doc["tags"]), " ".join(doc["headings"]),
                            doc["body"],
                        ))

                for doc in documents:
                    for link in doc["links"]:
                        target_id = self._resolve_link(
                            doc["source"], link["normalized"],
                            source_paths, source_names, global_names,
                            link["destination"],
                        )
                        resolved_count += target_id is not None
                        db.execute("""
                            INSERT OR IGNORE INTO library_links (
                                source_document_id, target_raw,
                                target_normalized, alias, target_document_id
                            ) VALUES (?, ?, ?, ?, ?)
                        """, (
                            doc["id"], link["destination"], link["normalized"],
                            link["alias"], target_id,
                        ))

                meta = {
                    "schema_version": str(self.SCHEMA_VERSION),
                    "indexed_ns": str(indexed_ns),
                    "document_count": str(len(documents)),
                    "link_count": str(link_count),
                    "resolved_link_count": str(resolved_count),
                    "fts_enabled": "1" if self.fts_enabled else "0",
                }
                for key, value in meta.items():
                    db.execute(
                        "INSERT OR REPLACE INTO library_index_meta(key, value) VALUES (?, ?)",
                        (key, value),
                    )
                db.commit()
            except Exception:
                db.rollback()
                raise

        return {
            "status": "ok",
            "document_count": len(documents),
            "link_count": link_count,
            "resolved_link_count": resolved_count,
            "unresolved_link_count": link_count - resolved_count,
            "fts_enabled": self.fts_enabled,
            "indexed_ns": indexed_ns,
            "database": str(self.db_path),
        }

    @staticmethod
    def _decode_row(row: sqlite3.Row, include_content: bool = False) -> dict[str, Any]:
        item = dict(row)
        item["tags"] = _json_load(item.pop("tags_json", "[]"), [])
        item["headings"] = _json_load(item.pop("headings_json", "[]"), [])
        item["wiki_links"] = _json_load(item.pop("wiki_links_json", "[]"), [])
        item["metadata"] = _json_load(item.pop("metadata_json", "{}"), {})
        if not include_content:
            item.pop("content", None)
        if "_rank" in item:
            item.pop("_rank", None)
        return item

    def list_documents(
        self,
        source: str | None = None,
        limit: int = 1000,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        limit = max(1, min(int(limit), 5000))
        offset = max(0, int(offset))
        sql = "SELECT * FROM library_documents"
        params: list[Any] = []
        if source:
            sql += " WHERE source = ?"
            params.append(source)
        sql += " ORDER BY title COLLATE NOCASE, source, path LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        with self._connect() as db:
            rows = db.execute(sql, params).fetchall()
        return [self._decode_row(row) for row in rows]

    @staticmethod
    def _fts_query(query: str) -> str:
        tokens = re.findall(r'"[^"]+"|\S+', query.strip())
        result = []

        for token in tokens:
            if token.startswith('"') and token.endswith('"') and len(token) >= 2:
                term = token[1:-1].replace('""', '"')
                quoted = '"' + term.replace('"', '""') + '"'
            else:
                term = token
                if not re.search(r"\w", term, re.UNICODE):
                    continue
                quoted = '"' + term.replace('"', '""') + '"*'
            if term.strip():
                result.append(quoted)

        return " AND ".join(result)

    def search(
        self,
        query: str,
        source: str | None = None,
        role: str | None = None,
        doc_type: str | None = None,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        query = query.strip()
        if not query:
            return self.list_documents(source=source, limit=limit, offset=offset)

        limit = max(1, min(int(limit), 500))
        offset = max(0, int(offset))

        if self.fts_enabled:
            fts_query = self._fts_query(query)
            if not fts_query:
                return []

            clauses = ["library_fts MATCH ?"]
            params: list[Any] = [fts_query]
            for field, value in (
                ("source", source), ("role", role),
                ("doc_type", doc_type), ("status", status),
            ):
                if value:
                    clauses.append(f"d.{field} = ?")
                    params.append(value)

            params.extend([limit, offset])
            sql = f"""
                SELECT d.*,
                    bm25(library_fts, 0.0, 5.0, 1.0, 0.7, 0.8, 0.8, 1.5, 2.0, 1.0) AS _rank
                FROM library_fts
                JOIN library_documents d
                    ON d.id = library_fts.document_id
                WHERE {' AND '.join(clauses)}
                ORDER BY _rank ASC, d.title COLLATE NOCASE
                LIMIT ? OFFSET ?
            """
            with self._connect() as db:
                rows = db.execute(sql, params).fetchall()
            return [self._decode_row(row) for row in rows]

        # Fallback for SQLite builds without FTS5. Intended for small libraries.
        tokens = [token.casefold() for token in re.findall(r"\w+", query, re.UNICODE)]
        with self._connect() as db:
            rows = db.execute("SELECT * FROM library_documents").fetchall()
        results = []
        for row in rows:
            doc = self._decode_row(row, include_content=True)
            if source and doc["source"] != source:
                continue
            if role and doc["role"] != role:
                continue
            if doc_type and doc["doc_type"] != doc_type:
                continue
            if status and doc["status"] != status:
                continue
            haystack = " ".join([
                doc["title"], doc["path"], doc["role"], doc["doc_type"] or "",
                doc["status"] or "", doc["content"], " ".join(doc["tags"]),
                " ".join(doc["headings"]),
            ]).casefold()
            if all(token in haystack for token in tokens):
                doc.pop("content", None)
                results.append(doc)

        results.sort(key=lambda d: d["title"].casefold())
        return results[offset:offset + limit]

    def get_document(self, source: str, relative_path: str) -> dict[str, Any] | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM library_documents WHERE source = ? AND path = ?",
                (source, relative_path),
            ).fetchone()
        return self._decode_row(row, include_content=True) if row else None

    def outgoing_links(self, source: str, relative_path: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            row = db.execute(
                "SELECT id FROM library_documents WHERE source = ? AND path = ?",
                (source, relative_path),
            ).fetchone()
            if not row:
                return []
            rows = db.execute("""
                SELECT l.target_raw, l.target_normalized, l.alias,
                       target.id AS target_id, target.source AS target_source,
                       target.path AS target_path, target.title AS target_title
                FROM library_links l
                LEFT JOIN library_documents target
                    ON target.id = l.target_document_id
                WHERE l.source_document_id = ?
                ORDER BY l.target_raw
            """, (row["id"],)).fetchall()
        return [dict(item) for item in rows]

    def backlinks(self, source: str, relative_path: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            target = db.execute(
                "SELECT id FROM library_documents WHERE source = ? AND path = ?",
                (source, relative_path),
            ).fetchone()
            if not target:
                return []
            rows = db.execute("""
                SELECT source.id, source.source, source.role, source.path,
                       source.title, l.target_raw, l.alias
                FROM library_links l
                JOIN library_documents source
                    ON source.id = l.source_document_id
                WHERE l.target_document_id = ?
                ORDER BY source.title COLLATE NOCASE
            """, (target["id"],)).fetchall()
        return [dict(item) for item in rows]

    def stats(self) -> dict[str, Any]:
        with self._connect() as db:
            counts = {
                "document_count": db.execute(
                    "SELECT count(*) FROM library_documents"
                ).fetchone()[0],
                "link_count": db.execute(
                    "SELECT count(*) FROM library_links"
                ).fetchone()[0],
                "resolved_link_count": db.execute(
                    "SELECT count(*) FROM library_links WHERE target_document_id IS NOT NULL"
                ).fetchone()[0],
            }
            meta = {
                row["key"]: row["value"]
                for row in db.execute("SELECT key, value FROM library_index_meta")
            }
        return {
            **counts,
            "fts_enabled": self.fts_enabled,
            "indexed_ns": int(meta["indexed_ns"]) if meta.get("indexed_ns") else None,
            "schema_version": self.SCHEMA_VERSION,
            "database": str(self.db_path),
        }
