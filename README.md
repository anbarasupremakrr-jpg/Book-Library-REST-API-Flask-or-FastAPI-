# Book Library REST API

A simple CRUD REST API for books, built with **Flask** and **SQLite**.
Made for the VirtualWorks Python Development internship (Task 4).

## Features
- `GET /books` – list all books
- `GET /books/<id>` – get one book
- `POST /books` – add a book
- `PUT /books/<id>` – update a book
- `DELETE /books/<id>` – delete a book
- Input validation (title, author required; year must be a number)
- Consistent error shape: `{"error": "message"}`
- Seeds 8 books from `seed_books.json` on first start (only if the table is empty)

## Setup
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
The API runs at http://127.0.0.1:5000

## Example
```bash
curl -X POST http://127.0.0.1:5000/books \
  -H "Content-Type: application/json" \
  -d '{"title": "Learning to Fly Kites", "author": "Sana Qureshi", "year": 2024}'
```

## Run tests
```bash
pytest -v
```
The 12 tests follow `api_test_plan.md` and use a temporary database, so real data is never touched.

## Project structure
```
app.py
seed_books.json
api_test_plan.md
requirements.txt
tests/test_books.py
```
