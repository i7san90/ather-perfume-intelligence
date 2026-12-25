from pathlib import Path
from src.parser import parse_page

def test_parse_basic_metadata():
    html = Path("tests/fixtures/perfume.html").read_text(encoding="utf-8")
    row = parse_page(html, "https://www.example.test/perfume/example")
    assert row["name"] == "Example Eau de Parfum"
    assert row["canonical_url"] == "https://www.example.test/perfume/example-eau-de-parfum"
    assert row["image_url"] == "https://www.example.test/images/example.jpg"
    assert row["description"] == "A test fixture only."
    assert row["top_notes_json"] is None

def test_extract_product_fields_from_json_ld_graph():
    html = """
    <html><head><script type="application/ld+json">
    {"@graph":[{"@type":"Product","name":"Amber Night","brand":{"@type":"Brand","name":"House A"},
    "image":["/amber.jpg"],"aggregateRating":{"@type":"AggregateRating","ratingValue":"4.6","reviewCount":"125"}}]}
    </script></head><body></body></html>
    """
    row = parse_page(html, "https://www.example.test/perfume/amber-night")
    assert row["name"] == "Amber Night"
    assert row["brand"] == "House A"
    assert row["image_url"] == "https://www.example.test/amber.jpg"
    assert row["rating"] == "4.6"
    assert row["rating_count"] == "125"
