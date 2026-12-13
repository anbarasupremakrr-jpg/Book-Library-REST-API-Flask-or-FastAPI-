import pytest

from app import create_app


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """Fresh temporary database; tests run in order and share state (as in the test plan)."""
    db_file = tmp_path_factory.mktemp("db") / "test_books.db"
    app = create_app(db_file)
    app.config["TESTING"] = True
    return app.test_client()


NEW_BOOK = {"title": "Learning to Fly Kites", "author": "Sana Qureshi", "year": 2024}


def test_01_list_books(client):
    r = client.get("/books")
    assert r.status_code == 200
    books = r.get_json()
    assert len(books) == 8
    for b in books:
        assert {"id", "title", "author", "year"} <= set(b)


def test_02_get_first_book(client):
    r = client.get("/books/1")
    assert r.status_code == 200
    assert r.get_json()["id"] == 1
    assert r.get_json()["title"] == "Monsoon Letters"


def test_03_create_book(client):
    r = client.post("/books", json=NEW_BOOK)
    assert r.status_code == 201
    body = r.get_json()
    assert body["id"] == 9
    assert body["title"] == NEW_BOOK["title"]


def test_04_missing_title(client):
    r = client.post("/books", json={"author": "No Title", "year": 2020})
    assert r.status_code == 400
    assert "title" in r.get_json()["error"]


def test_05_missing_author(client):
    r = client.post("/books", json={"title": "No Author", "year": 2020})
    assert r.status_code == 400
    assert "author" in r.get_json()["error"]


def test_06_bad_year(client):
    r = client.post("/books", json={"title": "Bad Year", "author": "X", "year": "twenty"})
    assert r.status_code == 400
    assert "year" in r.get_json()["error"]


def test_07_not_json_or_empty_body(client):
    r = client.post("/books", data="this is not json", content_type="text/plain")
    assert r.status_code == 400
    r = client.post("/books", data="", content_type="application/json")
    assert r.status_code == 400


def test_08_update_book(client):
    r = client.put("/books/9", json={**NEW_BOOK, "year": 2025})
    assert r.status_code == 200
    assert r.get_json()["year"] == 2025


def test_09_update_missing_book(client):
    r = client.put("/books/999", json=NEW_BOOK)
    assert r.status_code == 404


def test_10_delete_book(client):
    r = client.delete("/books/9")
    assert r.status_code in (200, 204)


def test_11_get_deleted_book(client):
    r = client.get("/books/9")
    assert r.status_code == 404


def test_12_non_numeric_id(client):
    r = client.get("/books/abc")
    assert r.status_code in (400, 404)
