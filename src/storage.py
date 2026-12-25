import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/perfumes.sqlite3")

SCHEMA = """
CREATE TABLE IF NOT EXISTS perfumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL UNIQUE,
    canonical_url TEXT,
    name TEXT,
    brand TEXT,
    description TEXT,
    image_url TEXT,
    release_year TEXT,
    perfumer TEXT,
    gender TEXT,
    concentration TEXT,
    fragrance_family TEXT,
    top_notes_json TEXT,
    middle_notes_json TEXT,
    base_notes_json TEXT,
    accords_json TEXT,
    rating TEXT,
    rating_count TEXT,
    structured_data_json TEXT,
    retrieved_at TEXT NOT NULL
);
"""

def connect(db_path=DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn

def has_source_url(source_url, db_path=DB_PATH):
    conn = connect(db_path)
    try:
        return conn.execute(
            "SELECT 1 FROM perfumes WHERE source_url = ? LIMIT 1", (source_url,)
        ).fetchone() is not None
    finally:
        conn.close()

def upsert_record(record, db_path=DB_PATH):
    fields = [
        "source_url", "canonical_url", "name", "brand", "description",
        "image_url", "release_year", "perfumer", "gender", "concentration",
        "fragrance_family", "top_notes_json", "middle_notes_json",
        "base_notes_json", "accords_json", "rating", "rating_count",
        "structured_data_json", "retrieved_at"
    ]
    values = [record.get(key) for key in fields]
    placeholders = ",".join("?" for _ in fields)
    updates = ",".join(
            f"{key}=COALESCE(NULLIF(excluded.{key}, ''), perfumes.{key})"
            for key in fields[1:]
        )
    conn = connect(db_path)
    try:
        conn.execute(
            f"INSERT INTO perfumes ({','.join(fields)}) VALUES ({placeholders}) "
            f"ON CONFLICT(source_url) DO UPDATE SET {updates}",
            values
        )
        conn.commit()
    finally:
        conn.close()

def count_records(db_path=DB_PATH):
    conn = connect(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM perfumes").fetchone()[0]
    finally:
        conn.close()

def set_progress(data, path=Path("data/progress.json")):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
