import json
from pathlib import Path

from app.library.reader import Library


def test_library_config_exists():
    config = Path("config/library.json")
    assert config.is_file()

    data = json.loads(config.read_text())
    assert data["vault_root"]
    assert "01.Личное" in data["exclude_roots"]
    assert "07_Personal" in data["exclude_roots"]


def test_library_scan():
    library = Library(Path("config/library.json"))
    index = library.scan()

    assert index.documents
    assert all(doc.path.endswith(".md") for doc in index.documents)
    assert all(not doc.path.startswith("01.Личное/") for doc in index.documents)
    assert all(not doc.path.startswith("07_Personal/") for doc in index.documents)


def test_search():
    library = Library(Path("config/library.json"))
    index = library.scan()

    result = index.search("engineering")

    assert isinstance(result, list)


def test_denied_personal_path():
    library = Library(Path("config/library.json"))

    try:
        library.read("01.Личное/example.md")
    except PermissionError:
        return

    raise AssertionError("Personal scope was not denied")
