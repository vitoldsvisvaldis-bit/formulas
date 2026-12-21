import json
from pathlib import Path

from app.library import Library


CONFIG = Path("config/library.json")


def main() -> None:
    library = Library(CONFIG)

    documents = library.scan()

    assert documents, "library returned no documents"

    assert all(doc.id for doc in documents)
    assert all(doc.path.endswith(".md") for doc in documents)

    assert all(
        not doc.path.startswith("01.Личное/")
        for doc in documents
    )

    assert all(
        not doc.path.startswith("07_Personal/")
        for doc in documents
    )

    assert all(
        not doc.path.startswith(".obsidian/")
        for doc in documents
    )

    assert all(
        not doc.path.startswith("TEMP/")
        for doc in documents
    )

    results = library.search(
        documents,
        "architecture",
    )

    assert isinstance(results, list)

    catalog_path = library.save_catalog(documents)

    assert catalog_path.is_file()

    catalog = json.loads(
        catalog_path.read_text(encoding="utf-8")
    )

    assert catalog["schema_version"] == 1
    assert catalog["document_count"] == len(documents)

    print(f"LIBRARY_DOCUMENTS={len(documents)}")
    print(f"ARCHITECTURE_RESULTS={len(results)}")
    print(f"CATALOG={catalog_path}")
    print("LIBRARY CORE: PASS")


if __name__ == "__main__":
    main()
