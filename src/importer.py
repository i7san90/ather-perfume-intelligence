"""Import user-provided or openly licensed perfume datasets without crawling websites."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from .storage import upsert_record, count_records

TEXT_FIELDS = (\n    "source_url",
    "canonical_url", "name", "brand", "description", "image_url",
    "release_year", "perfumer", "gender", "concentration",
    "fragrance_family", "rating", "rating_count",
)
JSON_FIELDS = (
    "top_notes_json", "middle_notes_json", "base_notes_json",
    "accords_json", "structured_data_json",
)
ALIASES = {
    "url": "source_url",
    "product_url": "source_url",
    "perfume_name": "name",
    "title": "name",
    "house": "brand",
    "manufacturer": "brand",
    "year": "release_year",
    "nose": "perfumer",
    "perfumer_name": "perfumer",
    "for": "gender",
    "type": "concentration",
    "family": "fragrance_family",
    "top_notes": "top_notes_json",
    "heart_notes": "middle_notes_json",
    "middle_notes": "middle_notes_json",
    "base_notes": "base_notes_json",
    "accords": "accords_json",
    "votes": "rating_count",
    "review_count": "rating_count",
}

def _json_value(value):
    if value is None or value == "":
        return None
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return json.dumps(parsed, ensure_ascii=False)
        except json.JSONDecodeError:
            return json.dumps([part.strip() for part in value.split(",") if part.strip()], ensure_ascii=False)
    return json.dumps(value, ensure_ascii=False)

def normalize_record(row, source_name="user_import"):
    normalized = {}
    for key, value in row.items():
        if key is None:
            continue
        field = ALIASES.get(str(key).strip().lower(), str(key).strip().lower())
        if field in TEXT_FIELDS and value not in (None, ""):
            normalized[field] = str(value).strip()
        elif field in JSON_FIELDS:
            normalized[field] = _json_value(value)
    source_url = normalized.get("source_url")
    if not source_url:
        raise ValueError("Every imported record must contain source_url (or url/product_url).")
    if not source_url.startswith(("https://", "http://", "urn:", "dataset:")):
        raise ValueError(f"Unsupported source_url identifier: {source_url}")
    normalized["source_url"] = source_url
    normalized.setdefault("canonical_url", source_url)
    normalized["retrieved_at"] = datetime.now(timezone.utc).isoformat()
    normalized["structured_data_json"] = normalized.get("structured_data_json") or json.dumps(
        {"import_source": source_name}, ensure_ascii=False
    )
    return normalized

def import_dataset(path, db_path=None):
    """Import CSV or JSON (array of objects / {records: [...]}) into SQLite."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            records = list(csv.DictReader(stream))
    elif suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        records = payload.get("records", []) if isinstance(payload, dict) else payload
        if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
            raise ValueError("JSON input must be an array of objects or an object with a records array.")
    else:
        raise ValueError("Supported import formats are .csv and .json.")
    imported = 0
    for row in records:
        normalized = normalize_record(row, source_name=path.name)
        if db_path is None:
            upsert_record(normalized)
        else:
            upsert_record(normalized, db_path)
        imported += 1
    total = count_records() if db_path is None else count_records(db_path)
    return {"imported": imported, "stored_total": total, "source_file": path.name}
