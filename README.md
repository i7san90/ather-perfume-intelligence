# Ather Perfume Intelligence

A compliant, resumable starter project for collecting perfume-page metadata from Fragrantica Arabia, subject to written authorization, the site's crawl policy, and applicable reuse rights.

## Current status
- Starter code only; this is **not** a completed 100-perfume extraction.
- No real Fragrantica records are fabricated or bundled.
- The live pilot is blocked until the site owner confirms the permitted scope and the crawler can retrieve and honor robots.txt.
- The collector never bypasses Cloudflare, CAPTCHAs, login walls, rate limits, or other access controls.

## Features
- Explicit URL allowlist in `data/approved_urls.txt`.
- Fail-closed robots.txt check.
- Conservative delay and maximum of 100 pages per run.
- Resume-safe SQLite storage with unique source URLs.
- CSV and XLSX exports.
- Metadata and JSON-LD extraction.
- No raw HTML archival by default.\n- Offline CSV/JSON import for user-provided or openly licensed datasets.\n- Import normalization for common perfume catalog column names.\n- Import is idempotent by source URL and does not make network requests.

## Windows setup
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Configure
1. Retain written authorization for the intended collection and reuse.
2. Confirm allowed paths and rate limits with the site owner.
3. Add only approved perfume detail-page URLs to `data/approved_urls.txt`.
4. Set the contact field in `.env.example` / `.env` to a real project contact.
5. Keep `MAX_PAGES=100` and `REQUEST_DELAY_SECONDS=3` for the pilot.

## Run
```powershell
python -m src.cli collect
python -m src.cli export
```

The collector stops if robots.txt is unavailable, access is denied, or the server returns 429. This is intentional.

## Outputs
- `data/perfumes.sqlite3`
- `data/perfumes.csv`
- `data/perfumes.xlsx`
- `data/progress.json` (created during collection)

## Data model
The SQLite `perfumes` table stores source URL, canonical URL, name, brand, description, image URL, release year, perfumer, gender, concentration, fragrance family, note groups, accords, ratings, JSON-LD, and retrieval time. Missing fields remain null; they are never inferred.

## Pilot acceptance criteria
- Up to 100 explicitly approved URLs processed (live crawler pilot).\n- Offline import tests cover CSV/JSON ingestion and source URL validation.
- Every row has source URL and retrieval timestamp.
- No robots disallowance or access-control bypass.
- Duplicate source URLs are updated rather than duplicated.
- Export row counts match SQLite.
- Missing-field coverage report reviewed before expanding.

## GitHub
This repository contains source code and test fixtures only. Runtime databases, exports, credentials, and progress files are excluded by .gitignore.
