from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
TAG_RE = re.compile(r"(?<!\w)#([A-Za-z0-9_/\-]+)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


@dataclass(frozen=True)
class LibraryDocument:
    path: str
    title: str
    size: int
    modified_ns: int
    headings: tuple[str, ...]
    wiki_links: tuple[str, ...]
    tags: tuple[str, ...]


class LibraryIndex:
    def __init__(self, documents: list[LibraryDocument]) -> None:
        self.documents = tuple(documents)

    def as_dict(self) -> dict[str, Any]:
        return {
            "document_count": len(self.documents),
            "documents": [asdict(doc) for doc in self.documents],
        }

    def search(self, query: str) -> list[LibraryDocument]:
        needle = query.strip().lower()
        if not needle:
            return list(self.documents)

        result = []

        for doc in self.documents:
            haystack = " ".join(
                (
                    doc.path,
                    doc.title,
                    " ".join(doc.headings),
                    " ".join(doc.wiki_links),
                    " ".join(doc.tags),
                )
            ).lower()

            if needle in haystack:
                result.append(doc)

        return result


class Library:
    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path
        self.config = self._load_config()

        self.vault_root = Path(self.config["vault_root"]).resolve()
        self.include_roots = tuple(self.config.get("include_roots", ()))
        self.exclude_roots = tuple(self.config.get("exclude_roots", ()))

    def _load_config(self) -> dict[str, Any]:
        with self.config_path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _allowed(self, relative_path: Path) -> bool:
        parts = relative_path.parts

        if not parts:
            return False

        if parts[0] in self.exclude_roots:
            return False

        if parts[0] not in self.include_roots:
            return False

        return True

    def scan(self) -> LibraryIndex:
        if not self.vault_root.is_dir():
            raise FileNotFoundError(
                f"Vault root does not exist: {self.vault_root}"
            )

        documents: list[LibraryDocument] = []

        for path in sorted(self.vault_root.rglob("*.md")):
            relative = path.relative_to(self.vault_root)

            if not self._allowed(relative):
                continue

            stat = path.stat()
            text = path.read_text(encoding="utf-8", errors="replace")

            headings = []
            for line in text.splitlines():
                match = HEADING_RE.match(line)
                if match:
                    headings.append(match.group(2))

            wiki_links = sorted(set(WIKILINK_RE.findall(text)))
            tags = sorted(set(TAG_RE.findall(text)))

            documents.append(
                LibraryDocument(
                    path=relative.as_posix(),
                    title=path.stem,
                    size=stat.st_size,
                    modified_ns=stat.st_mtime_ns,
                    headings=tuple(headings),
                    wiki_links=tuple(wiki_links),
                    tags=tuple(tags),
                )
            )

        return LibraryIndex(documents)

    def read(self, relative_path: str) -> str:
        candidate = (self.vault_root / relative_path).resolve()

        try:
            candidate.relative_to(self.vault_root)
        except ValueError as exc:
            raise PermissionError("Path escapes vault root") from exc

        relative = candidate.relative_to(self.vault_root)

        if candidate.suffix.lower() != ".md":
            raise PermissionError("Only Markdown documents are exposed")

        if not self._allowed(relative):
            raise PermissionError("Document is outside the allowed library scope")

        return candidate.read_text(
            encoding="utf-8",
            errors="replace",
        )
