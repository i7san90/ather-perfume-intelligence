# Ather Perfume Intelligence

A resumable perfume-data workspace with an offline importer and a conservative, authorization-gated website collector.

## Current status
- Starter and data-ingestion tools; this is **not** a completed 100-perfume extraction.
- No live Fragrantica records are fabricated or bundled.
- Live collection remains disabled operationally until the site owner's permitted scope is confirmed and robots.txt can be retrieved and honored.
- The collector never bypasses Cloudflare, CAPTCHAs, login walls, rate limits, or other access controls.

## Features
- Offline CSV and JSON import for datasets the user owns or is licensed to use.
- Column normalization for common perfume catalog fields.
- Resume-safe SQLite storage with unique source URLs.
- CSV and XLSX exports.
- Metadata and JSON-LD extraction for explicitly approved pages.
- Fail-closed robots.txt check, conservative delay, and a maximum of 100 pages per run.
- No raw HTML archival by default.

## Windows setup
```powershell
py -3 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Import a licensed/open dataset
The importer works offline and does not visit URLs found in the input file.

CSV:
```powershell
python -m src.cli import --file .\\data\\licensed_catalog.csv
```

JSON may be an array of objects or an object containing a `records` array:
```powershell
python -m src.cli import --file .\\data\\licensed_catalog.json
```

Every record must include `source_url`, `url`, or `product_url`. Common aliases include `perfume_name`, `title`, `house`, `manufacturer`, `year`, `nose`, `perfumer_name`, `top_notes`, `heart_notes`, `middle_notes`, `base_notes`, `accords`, `votes`, and `review_count`. Missing values remain empty; importing partial records does not erase previously known values.

## Export
```powershell
python -m src.cli export
```

Outputs:
- `data/perfumes.sqlite3`
- `data/perfumes.csv`
- `data/perfumes.xlsx`

## Optional live collection
Only after written authorization and confirmation of the allowed paths and rate limits:
1. Add explicitly approved perfume detail-page URLs to `data/approved_urls.txt`.
2. Set the project contact in `.env`.
3. Keep `MAX_PAGES=100` and `REQUEST_DELAY_SECONDS=3` for the pilot.
4. Run:
```powershell
python -m src.cli collect
```

The collector stops if robots.txt is unavailable, access is denied, the server redirects, or a 429 response is received. This is intentional.

## Data model
SQLite stores source URL, canonical URL, name, brand, description, image URL, release year, perfumer, gender, concentration, fragrance family, note groups, accords, ratings, structured data, and retrieval time. Unknown fields are not inferred.

## Pilot acceptance criteria
- Imported or approved records have a stable source identifier.
- Duplicate source URLs update rather than duplicate rows.
- Partial updates preserve existing non-empty values.
- Export row counts match SQLite.
- Field coverage is reviewed before expanding a dataset.
- Live collection never proceeds against a disallowed path or access control.

## GitHub
The repository contains source code and test fixtures. Runtime databases, exports, credentials, and progress files are excluded by `.gitignore`.
