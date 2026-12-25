from src.storage import count_records, has_source_url, upsert_record

def test_upsert_is_idempotent_and_url_can_be_resumed(tmp_path):
    db = tmp_path / "test.sqlite3"
    record = {
        "source_url": "https://www.example.test/perfume/test",
        "name": "Test perfume",
        "retrieved_at": "2026-12-25T00:00:00+00:00",
    }

    assert not has_source_url(record["source_url"], db)
    upsert_record(record, db)
    assert has_source_url(record["source_url"], db)
    assert count_records(db) == 1

    record["name"] = "Updated test perfume"
    upsert_record(record, db)
    assert count_records(db) == 1
