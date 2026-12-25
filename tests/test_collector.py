from src import collector

def test_load_urls_deduplicates_and_applies_cap(tmp_path, monkeypatch):
    url_file = tmp_path / "approved_urls.txt"
    url_file.write_text(
        "# approved only\n"
        "https://www.fragranticarabia.com/perfume/a\n"
        "https://www.fragranticarabia.com/perfume/a\n"
        "https://www.fragranticarabia.com/perfume/b\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(collector, "MAX_PAGES", 1)
    assert collector.load_urls(url_file) == [
        "https://www.fragranticarabia.com/perfume/a"
    ]
