from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


WIKILINK_RE = re.compile(
    r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]"
)

TAG_RE = re.compile(r"(?<!\w)#([A-Za-z0-9_/\-]+)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*", re.DOTALL)
KEY_VALUE_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$")


@dataclass(frozen=True)
class LibrarySource:
    source_id: str
    role: str
    root: Path


@dataclass(frozen=True)
class LibraryDocument:
    id: str
    source: str
    role: str
    path: str
    title: str
    doc_type: str | None
    status: str | None
    tags: tuple[str, ...]
    headings: tuple[str, ...]
    wiki_links: tuple[str, ...]
    size_bytes: int
    modified_ns: int
    sha256: str


class Library:
    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path.resolve()
        self.config = self._load_config(self.config_path)

        self.sources = tuple(
            LibrarySource(
                source_id=item["id"],
                role=item["role"],
                root=Path(item["root"]).resolve(),
            )
            for item in self.config["sources"]
        )

        self.excluded_roots = tuple(
            self.config.get("excluded_relative_roots", ())
        )

    @staticmethod
    def _load_config(path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _excluded(self, relative_path: Path) -> bool:
        parts = relative_path.parts
        return bool(parts) and parts[0] in self.excluded_roots

    @staticmethod
    def _frontmatter(text: str) -> dict[str, Any]:
        match = FRONTMATTER_RE.match(text)

        if not match:
            return {}

        result: dict[str, Any] = {}

        for line in match.group(1).splitlines():
            item = KEY_VALUE_RE.match(line)

            if not item:
                continue

            key, value = item.groups()
            value = value.strip().strip('"').strip("'")

            if value.startswith("[") and value.endswith("]"):
                values = value[1:-1].split(",")
                result[key] = tuple(
                    part.strip().strip('"').strip("'")
                    for part in values
                    if part.strip()
                )
            else:
                result[key] = value

        return result

    @staticmethod
    def _document_id(source_id: str, relative: Path) -> str:
        raw = f"{source_id}:{relative.as_posix()}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:16]

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()

        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                digest.update(chunk)

        return digest.hexdigest()

    def scan(self) -> list[LibraryDocument]:
        documents: list[LibraryDocument] = []

        for source in self.sources:
            if not source.root.is_dir():
                raise FileNotFoundError(
                    f"Library source does not exist: {source.root}"
                )

            for path in sorted(source.root.rglob("*.md")):
                relative = path.relative_to(source.root)

                if self._excluded(relative):
                    continue

                text = path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )

                metadata = self._frontmatter(text)

                headings = tuple(
                    match.group(2)
                    for line in text.splitlines()
                    if (match := HEADING_RE.match(line))
                )

                wiki_links = tuple(
                    sorted(set(WIKILINK_RE.findall(text)))
                )

                content_tags = set(TAG_RE.findall(text))

                declared_tags = metadata.get("tags", ())

                if isinstance(declared_tags, str):
                    declared_tags = (declared_tags,)

                tags = tuple(
                    sorted(content_tags | set(declared_tags))
                )

                stat = path.stat()

                documents.append(
                    LibraryDocument(
                        id=self._document_id(source.source_id, relative),
                        source=source.source_id,
                        role=source.role,
                        path=relative.as_posix(),
                        title=str(metadata.get("title") or path.stem),
                        doc_type=(
                            str(metadata["type"])
                            if metadata.get("type") is not None
                            else None
                        ),
                        status=(
                            str(metadata["status"])
                            if metadata.get("status") is not None
                            else None
                        ),
                        tags=tags,
                        headings=headings,
                        wiki_links=wiki_links,
                        size_bytes=stat.st_size,
                        modified_ns=stat.st_mtime_ns,
                        sha256=self._sha256(path),
                    )
                )

        return documents

    def search(
        self,
        documents: list[LibraryDocument],
        query: str,
    ) -> list[LibraryDocument]:
        needle = query.strip().lower()

        if not needle:
            return list(documents)

        result: list[LibraryDocument] = []

        for document in documents:
            haystack = " ".join(
                (
                    document.source,
                    document.role,
                    document.path,
                    document.title,
                    document.doc_type or "",
                    document.status or "",
                    " ".join(document.tags),
                    " ".join(document.headings),
                    " ".join(document.wiki_links),
                )
            ).lower()

            if needle in haystack:
                result.append(document)

        return result

    def read(
        self,
        source_id: str,
        relative_path: str,
    ) -> str:
        source = next(
            (
                item
                for item in self.sources
                if item.source_id == source_id
            ),
            None,
        )

        if source is None:
            raise KeyError(f"Unknown library source: {source_id}")

        candidate = (source.root / relative_path).resolve()

        try:
            relative = candidate.relative_to(source.root)
        except ValueError as exc:
            raise PermissionError(
                "Library path escapes source root"
            ) from exc

        if candidate.suffix.lower() != ".md":
            raise PermissionError(
                "Only Markdown documents are readable"
            )

        if self._excluded(relative):
            raise PermissionError(
                "Document is outside the active library scope"
            )

        return candidate.read_text(
            encoding="utf-8",
            errors="replace",
        )

    def save_catalog(
        self,
        documents: list[LibraryDocument],
    ) -> Path:
        catalog_path = Path(
            self.config.get(
                "catalog",
                "run/library/catalog.json",
            )
        )

        if not catalog_path.is_absolute():
            catalog_path = self.config_path.parent.parent / catalog_path

        catalog_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        payload = {
            "schema_version": 1,
            "document_count": len(documents),
            "documents": [asdict(item) for item in documents],
        }

        catalog_path.write_text(
            json.dumps(
                payload,
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

        return catalog_path
