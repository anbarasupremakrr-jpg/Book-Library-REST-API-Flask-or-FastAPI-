import json
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException

BASE_DIR = Path(__file__).parent
SEED_FILE = BASE_DIR / "seed_books.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER NOT NULL
)
"""


def error(message, status):
    return jsonify({"error": message}), status


def row_to_dict(row):
    return {k: row[k] for k in ("id", "title", "author", "year")}


def validate_book(data):
    """Return (cleaned_dict, None) or (None, error_message)."""
    if not isinstance(data, dict):
        return None, "request body must be a JSON object"

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return None, "title is required"

    author = data.get("author")
    if not isinstance(author, str) or not author.strip():
        return None, "author is required"

    year = data.get("year")
    if year is None:
        return None, "year is required"
    if isinstance(year, bool) or not isinstance(year, int):
        return None, "year must be a number"

    return {"title": title.strip(), "author": author.strip(), "year": year}, None


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DATABASE"] = str(db_path or BASE_DIR / "books.db")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.execute(SCHEMA)
        # Seed only when the table is empty, so restarts never add duplicates.
        if db.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            with open(SEED_FILE, encoding="utf-8") as f:
                books = json.load(f)
            db.executemany(
                "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
                [(b["title"], b["author"], b["year"]) for b in books],
            )
        db.commit()
        db.close()

    init_db()

    @app.get("/books")
    def list_books():
        rows = get_db().execute("SELECT * FROM books ORDER BY id").fetchall()
        return jsonify([row_to_dict(r) for r in rows])

    @app.get("/books/<int:book_id>")
    def get_book(book_id):
        row = get_db().execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if row is None:
            return error("book not found", 404)
        return jsonify(row_to_dict(row))

    @app.post("/books")
    def create_book():
        data = request.get_json(silent=True)
        book, msg = validate_book(data)
        if msg:
            return error(msg, 400)
        db = get_db()
        cur = db.execute(
            "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
            (book["title"], book["author"], book["year"]),
        )
        db.commit()
        return jsonify({"id": cur.lastrowid, **book}), 201

    @app.put("/books/<int:book_id>")
    def update_book(book_id):
        db = get_db()
        if db.execute("SELECT 1 FROM books WHERE id = ?", (book_id,)).fetchone() is None:
            return error("book not found", 404)
        data = request.get_json(silent=True)
        book, msg = validate_book(data)
        if msg:
            return error(msg, 400)
        db.execute(
            "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
            (book["title"], book["author"], book["year"], book_id),
        )
        db.commit()
        return jsonify({"id": book_id, **book})

    @app.delete("/books/<int:book_id>")
    def delete_book(book_id):
        db = get_db()
        cur = db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        db.commit()
        if cur.rowcount == 0:
            return error("book not found", 404)
        return jsonify({"message": "book deleted"}), 200

    @app.errorhandler(HTTPException)
    def handle_http(exc):
        # Every error uses the same {"error": ...} shape.
        return error(exc.description if exc.code != 404 else "not found", exc.code)

    @app.errorhandler(Exception)
    def handle_unexpected(_exc):
        return error("internal server error", 500)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
