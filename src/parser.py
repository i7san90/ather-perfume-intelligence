import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def _first(*values):
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, (int, float)):
            return str(value)
    return None

def _nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from _nodes(item)
    elif isinstance(value, dict):
        if "@graph" in value:
            yield from _nodes(value["@graph"])
        else:
            yield value

def _name(value):
    if isinstance(value, dict):
        return _first(value.get("name"))
    return _first(value)

def _image(value):
    if isinstance(value, list):
        return _image(value[0]) if value else None
    if isinstance(value, dict):
        return _first(value.get("url"), value.get("contentUrl"))
    return _first(value)

def _product_data(structured):
    for document in structured:
        for node in _nodes(document):
            types = node.get("@type", [])
            if isinstance(types, str):
                types = [types]
            if any(str(t).lower() == "product" for t in types):
                rating = node.get("aggregateRating") or {}
                if isinstance(rating, list):
                    rating = rating[0] if rating else {}
                return {
                    "name": _name(node.get("name")),
                    "brand": _name(node.get("brand")),
                    "description": _first(node.get("description")),
                    "image_url": _image(node.get("image")),
                    "rating": _first(rating.get("ratingValue")) if isinstance(rating, dict) else None,
                    "rating_count": _first(
                        rating.get("ratingCount"), rating.get("reviewCount")
                    ) if isinstance(rating, dict) else None,
                }
    return {}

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

    product = _product_data(structured)
    image = _first(og_image.get("content") if og_image else None, product.get("image_url"))
    if image:
        image = urljoin(page_url, image)

    return {
        "source_url": page_url,
        "canonical_url": urljoin(page_url, canonical.get("href")) if canonical and canonical.get("href") else page_url,
        "name": _first(og_title.get("content") if og_title else None, product.get("name"), title),
        "brand": product.get("brand"),
        "description": _first(og_desc.get("content") if og_desc else None, product.get("description"), desc.get("content") if desc else None),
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
        "rating": product.get("rating"),
        "rating_count": product.get("rating_count"),
        "structured_data_json": json.dumps(structured, ensure_ascii=False) if structured else None,
    }
