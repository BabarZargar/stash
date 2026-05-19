
from project import detect_category, add_item, search_items, delete_item, format_item, load_data

# ─── detect_category ──────────────────────────────────────────────────────────

def test_detect_category_link():
    assert detect_category("check this out https://github.com/cs50") == "link"

def test_detect_category_link_www():
    assert detect_category("go to www.google.com for more info") == "link"

def test_detect_category_date_keyword():
    assert detect_category("meeting with prof tomorrow at 3pm") == "date"

def test_detect_category_date_pattern():
    assert detect_category("deadline is 2025-06-01") == "date"

def test_detect_category_file():
    assert detect_category("here is the report.pdf for review") == "file"

def test_detect_category_contact_email():
    assert detect_category("email me at john@example.com") == "contact"

def test_detect_category_contact_phone():
    assert detect_category("call me on +91 98765 43210") == "contact"

def test_detect_category_credential():
    assert detect_category("wifi password is sunny123") == "credential"

def test_detect_category_shopping():
    assert detect_category("buy milk and eggs on the way back") == "shopping"

def test_detect_category_idea():
    assert detect_category("idea: build a habit tracker app") == "idea"

def test_detect_category_fallback_note():
    assert detect_category("random thought with no specific markers") == "note"


# ─── add_item ─────────────────────────────────────────────────────────────────

def test_add_item_creates_entry(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("buy groceries")
    assert item["text"] == "buy groceries"
    assert item["category"] == "shopping"
    assert "id" in item
    assert "created_at" in item

def test_add_item_manual_tag(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("something random", tag="idea")
    assert item["category"] == "idea"

def test_add_item_increments_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item1 = add_item("first item")
    item2 = add_item("second item")
    assert item2["id"] == item1["id"] + 1

def test_add_item_persists_to_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("persisted note")
    data = load_data()
    assert len(data) == 1
    assert data[0]["text"] == "persisted note"


# ─── search_items ─────────────────────────────────────────────────────────────

def test_search_by_keyword(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("meeting with Ahmed at 5pm")
    add_item("buy tomatoes")
    results = search_items(query="Ahmed")
    assert len(results) == 1
    assert "Ahmed" in results[0]["text"]

def test_search_by_category(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("https://openai.com")
    add_item("meeting tomorrow")
    results = search_items(category="link")
    assert all(r["category"] == "link" for r in results)

def test_search_combined(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("meeting about project https://zoom.us/j/123")
    add_item("https://youtube.com watch later")
    results = search_items(query="zoom", category="link")
    assert len(results) == 1

def test_search_returns_empty_for_no_match(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("random note here")
    results = search_items(query="zzznomatch")
    assert results == []


# ─── delete_item ──────────────────────────────────────────────────────────────

def test_delete_existing_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("delete me")
    result = delete_item(item["id"])
    assert result is True
    assert load_data() == []

def test_delete_nonexistent_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    add_item("some note")
    result = delete_item(9999)
    assert result is False


# ─── format_item ──────────────────────────────────────────────────────────────

def test_format_item_contains_text(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("check out https://cs50.harvard.edu")
    formatted = format_item(item)
    assert "cs50.harvard.edu" in formatted

def test_format_item_contains_category(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("check out https://cs50.harvard.edu")
    formatted = format_item(item)
    assert "LINK" in formatted

def test_format_item_contains_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    item = add_item("test item")
    formatted = format_item(item)
    assert str(item["id"]) in formatted
