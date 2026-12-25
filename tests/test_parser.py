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
