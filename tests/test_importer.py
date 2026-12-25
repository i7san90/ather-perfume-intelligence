import json

import pytest

from src.importer import import_dataset, normalize_record
from src.storage import count_records, has_source_url

def test_normalize_common_dataset_columns():
    row = normalize_record({
        "url": "https://catalog.example/perfume/one",
        "perfume_name": "One",
        "house": "House",
        "top_notes": "bergamot, lemon",
        "votes": 42,
    })
    assert row["name"] == "One"
    assert row["brand"] == "House"
    assert json.loads(row["top_notes_json"]) == ["bergamot", "lemon"]
    assert row["rating_count"] == "42"

def test_import_csv_is_idempotent(tmp_path):
    source = tmp_path / "catalog.csv"
    source.write_text(
        "url,perfume_name,brand,year\n"
        "https://catalog.example/p/1,Perfume One,House,2020\n",
        encoding="utf-8",
    )
    db = tmp_path / "perfumes.sqlite3"
    first = import_dataset(source, db)
    second = import_dataset(source, db)
    assert first["imported"] == second["imported"] == 1
    assert count_records(db) == 1
    assert has_source_url("https://catalog.example/p/1", db)

def test_import_json_rejects_missing_source_url(tmp_path):
    source = tmp_path / "bad.json"
    source.write_text(json.dumps([{"name": "No source"}]), encoding="utf-8")
    with pytest.raises(ValueError, match="source_url"):
        import_dataset(source, tmp_path / "db.sqlite3")
