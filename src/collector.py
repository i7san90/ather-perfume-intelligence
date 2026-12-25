import os
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from dotenv import load_dotenv

from .parser import parse_page
from .storage import upsert_record, count_records, has_source_url, set_progress

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://www.fragranticarabia.com").rstrip("/")
USER_AGENT = os.getenv("USER_AGENT", "AtherPerfumeIntelligence/0.1")
DELAY = max(3.0, float(os.getenv("REQUEST_DELAY_SECONDS", "3")))
MAX_PAGES = min(100, max(1, int(os.getenv("MAX_PAGES", "100"))))
TIMEOUT = max(5, int(os.getenv("TIMEOUT_SECONDS", "20")))

def load_urls(path=Path("data/approved_urls.txt")):
    if not path.exists():
        return []
    urls = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return list(dict.fromkeys(urls))[:MAX_PAGES]

def collect():
    urls = load_urls()
    if not urls:
        raise RuntimeError("No approved URLs. Populate data/approved_urls.txt first.")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html"})
    robots_response = session.get(BASE_URL + "/robots.txt", timeout=TIMEOUT, allow_redirects=False)
    if robots_response.status_code != 200:
        raise RuntimeError(f"robots.txt unavailable or redirected (HTTP {robots_response.status_code}); collection stopped.")
    robots = RobotFileParser()
    robots.parse(robots_response.text.splitlines())

    base_host = urlparse(BASE_URL).netloc.lower()
    done, skipped, already_saved = 0, 0, 0
    for index, url in enumerate(urls, start=1):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.netloc.lower() != base_host:
            skipped += 1
            continue
        if not robots.can_fetch(USER_AGENT, url):
            skipped += 1
            continue
        if has_source_url(url):
            already_saved += 1
            continue
        response = session.get(url, timeout=TIMEOUT, allow_redirects=False)
        if 300 <= response.status_code < 400:
            raise RuntimeError(f"Redirect received for {url}; stopped to avoid following an unverified destination.")
        if response.status_code in (401, 403, 429):
            raise RuntimeError(f"Access restriction/status {response.status_code}; stopped without retry or bypass.")
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "").lower()
        if "text/html" not in content_type:
            raise RuntimeError(f"Unexpected content type for {url}: {content_type or 'missing'}; stopped.")
        record = parse_page(response.text, url)
        record["retrieved_at"] = datetime.now(timezone.utc).isoformat()
        upsert_record(record)
        done += 1
        set_progress({
            "target_limit": MAX_PAGES,
            "approved_urls": len(urls),
            "processed_this_run": done,
            "already_saved": already_saved,
            "skipped": skipped,
            "stored_total": count_records(),
            "last_url": url,
            "updated_at": datetime.now(timezone.utc).isoformat()
        })
        if index < len(urls):
            time.sleep(DELAY)
    return {
        "processed": done,
        "already_saved": already_saved,
        "skipped": skipped,
        "stored_total": count_records()
    }
