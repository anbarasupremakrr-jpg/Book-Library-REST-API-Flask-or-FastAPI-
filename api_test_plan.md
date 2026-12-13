# Book API: test plan

Fictional seed data: seed_books.json (8 books). Load it into the database the first time the app starts, only if
the table is empty, so a restart does not add duplicates.

Run these in order against a fresh database. Write each one as a pytest test with the test client.

| # | Request | Body | Expected |
|---|---|---|---|
| 1 | GET /books | | 200, a list of 8 books, each with id, title, author, year |
| 2 | GET /books/1 | | 200, the first book |
| 3 | POST /books | {"title": "Learning to Fly Kites", "author": "Sana Qureshi", "year": 2024} | 201, the new book with id 9 |
| 4 | POST /books | {"author": "No Title", "year": 2020} | 400, a message saying the title is required |
| 5 | POST /books | {"title": "No Author", "year": 2020} | 400, author is required |
| 6 | POST /books | {"title": "Bad Year", "author": "X", "year": "twenty"} | 400, year must be a number |
| 7 | POST /books | (not JSON, or an empty body) | 400, not 500 |
| 8 | PUT /books/9 | {"title": "Learning to Fly Kites", "author": "Sana Qureshi", "year": 2025} | 200, year is now 2025 |
| 9 | PUT /books/999 | any valid book | 404 |
| 10 | DELETE /books/9 | | 200 or 204 |
| 11 | GET /books/9 | | 404 |
| 12 | GET /books/abc | | 404 (or 400): never 500 |

Tips
- Use a separate database file for the tests (for example a temporary folder from pytest's tmp_path fixture), so the
  tests never change your real data.
- Return errors in one shape, for example {"error": "title is required"}.
- requirements.txt lists your packages with versions (python -m pip freeze > requirements.txt in your virtual environment).
