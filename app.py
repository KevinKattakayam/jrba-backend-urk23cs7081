import os
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")
BASE_DIR = Path(__file__).resolve().parent


# AI-assisted (ChatGPT), checked by me
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# AI-assisted (ChatGPT), checked by me
def init_db():
    conn = get_db()
    try:
        conn.executescript((BASE_DIR / "schema.sql").read_text())
        conn.executescript((BASE_DIR / "seed.sql").read_text())
        conn.commit()
    finally:
        conn.close()


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


# AI-assisted (ChatGPT), checked by me
def find_books(category=None, search=None, book_id=None):
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT b.id, b.title, b.author, b.category, b.copies,
                   b.copies - COUNT(l.id) AS available
            FROM books b
            LEFT JOIN loans l ON b.id = l.book_id
                AND l.returned_on IS NULL
            WHERE (? IS NULL OR LOWER(b.category) = LOWER(?))
              AND (? IS NULL OR INSTR(LOWER(b.title), LOWER(?)) > 0)
              AND (? IS NULL OR b.id = ?)
            GROUP BY b.id, b.title, b.author, b.category, b.copies
            ORDER BY b.id
        """, (category, category, search, search, book_id, book_id))
        return [dict(row) for row in rows]
    finally:
        conn.close()


# AI-assisted (ChatGPT), checked by me
@app.get("/books")
def get_books():
    category = request.args.get("category")
    search = request.args.get("search")
    books = find_books(category=category, search=search)
    return jsonify({"count": len(books), "books": books})


# AI-assisted (ChatGPT), checked by me
@app.get("/books/<int:book_id>")
def get_book(book_id):
    books = find_books(book_id=book_id)
    if not books:
        return jsonify({"error": "Book not found"}), 404
    return jsonify(books[0])


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_db()

    app.run(host="127.0.0.1", port=5000, debug=False)
