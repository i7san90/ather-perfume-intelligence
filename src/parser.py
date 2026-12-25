import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def _first(*values):
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None

def parse_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else None
    desc = soup.find("meta", attrs={"name": "description"})
    og_title = soup.find("meta", property="og:title")
    og_desc = soup.find("meta", property="og:description")
    og_image = soup.find("meta", property="og:image")
    canonical = soup.find("link", rel="canonical")

    structured = []
    for node in soup.find_all("script", type="application/ld+json"):
        raw = node.string or node.get_text()
        try:
            structured.append(json.loads(raw))
        except (json.JSONDecodeError, TypeError):
            continue

    image = _first(og_image.get("content") if og_image else None)
    if image:
        image = urljoin(page_url, image)

    return {
        "source_url": page_url,
        "canonical_url": urljoin(page_url, canonical.get("href")) if canonical and canonical.get("href") else page_url,
        "name": _first(og_title.get("content") if og_title else None, title),
        "brand": None,
        "description": _first(og_desc.get("content") if og_desc else None, desc.get("content") if desc else None),
        "image_url": image,
        "release_year": None,
        "perfumer": None,
        "gender": None,
        "concentration": None,
        "fragrance_family": None,
        "top_notes_json": None,
        "middle_notes_json": None,
        "base_notes_json": None,
        "accords_json": None,
        "rating": None,
        "rating_count": None,
        "structured_data_json": json.dumps(structured, ensure_ascii=False) if structured else None,
    }
