import os
import sqlite3
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, request

import loans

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
    if not 1 <= book_id <= 2**63 - 1:
        return jsonify({"error": "Book not found"}), 404

    books = find_books(book_id=book_id)
    if not books:
        return jsonify({"error": "Book not found"}), 404
    return jsonify(books[0])


def valid_api_key():
    expected = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")
    return request.headers.get("X-API-Key") == expected


# AI-assisted (ChatGPT), checked by me
def read_book_json():
    if not request.is_json:
        return None
    try:
        data = app.json.loads(request.get_data())
    except ValueError:
        return None
    return data if isinstance(data, dict) else {}


# AI-assisted (ChatGPT), checked by me
def validate_book(data):
    errors = {}

    for field in ("title", "author"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors[field] = "Required non-empty text"
        elif len(value.strip()) > 200:
            errors[field] = "Must be at most 200 characters"
        else:
            try:
                value.encode("utf-8")
            except UnicodeEncodeError:
                errors[field] = "Must contain valid Unicode text"

    if data.get("category") not in ("Tamil", "Fiction", "Biography", "Science"):
        errors["category"] = "Invalid category"

    copies = data.get("copies")
    if type(copies) is not int or not 0 <= copies <= 50:
        errors["copies"] = "Must be an integer between 0 and 50"

    return errors


# AI-assisted (ChatGPT), checked by me
@app.post("/books")
def create_book():
    if not valid_api_key():
        return jsonify({"error": "Invalid or missing API key"}), 401

    data = read_book_json()
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_book(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    conn = get_db()
    try:
        cursor = conn.execute("""
            INSERT INTO books (title, author, category, copies)
            VALUES (?, ?, ?, ?)
        """, (
            data["title"].strip(),
            data["author"].strip(),
            data["category"],
            data["copies"]
        ))
        book_id = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()

    return jsonify(find_books(book_id=book_id)[0]), 201


# AI-assisted (ChatGPT), checked by me
@app.put("/books/<int:book_id>")
def update_book(book_id):
    if not valid_api_key():
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not 1 <= book_id <= 2**63 - 1:
        return jsonify({"error": "Book not found"}), 404

    if not find_books(book_id=book_id):
        return jsonify({"error": "Book not found"}), 404

    data = read_book_json()
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400

    errors = validate_book(data)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    conn = get_db()
    try:
        cursor = conn.execute("""
            UPDATE books
            SET title = ?, author = ?, category = ?, copies = ?
            WHERE id = ?
        """, (
            data["title"].strip(),
            data["author"].strip(),
            data["category"],
            data["copies"],
            book_id
        ))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Book not found"}), 404
    finally:
        conn.close()

    return jsonify(find_books(book_id=book_id)[0])


# AI-assisted (ChatGPT), checked by me
@app.delete("/books/<int:book_id>")
def delete_book(book_id):
    if not valid_api_key():
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not 1 <= book_id <= 2**63 - 1:
        return jsonify({"error": "Book not found"}), 404

    conn = get_db()
    try:
        cursor = conn.execute(
            "DELETE FROM books WHERE id = ?", (book_id,)
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Book not found"}), 404

        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({
            "error": "Book cannot be deleted because it has loans"
        }), 409
    finally:
        conn.close()

    return "", 204


# AI-assisted (ChatGPT), checked by me
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


# AI-assisted (ChatGPT), checked by me
@app.post("/loans")
def borrow_book():
    if not valid_api_key():
        return jsonify({"error": "Invalid or missing API key"}), 401

    data = read_book_json()
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400

    book_id = data.get("book_id")
    member_id = data.get("member_id")
    borrowed_on = data.get("borrowed_on", date.today().isoformat())

    errors = {}

    if type(book_id) is not int or not 1 <= book_id <= 2**63 - 1:
        errors["book_id"] = "Must be a positive integer within the supported range"

    if type(member_id) is not int or not 1 <= member_id <= 2**63 - 1:
        errors["member_id"] = "Must be a positive integer within the supported range"

    try:
        if date.fromisoformat(borrowed_on).isoformat() != borrowed_on:
            raise ValueError
        due_on = loans.due_date(borrowed_on)
    except (TypeError, ValueError, OverflowError):
        errors["borrowed_on"] = "Must be a valid YYYY-MM-DD date"

    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")

        member = conn.execute(
            "SELECT id FROM members WHERE id = ?", (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        book = conn.execute(
            "SELECT copies FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        active_copies = conn.execute(
            "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_on IS NULL",
            (book_id,)
        ).fetchone()[0]

        if active_copies >= book["copies"]:
            return jsonify({"error": "No copies available"}), 409

        active_loans = conn.execute(
            "SELECT COUNT(*) FROM loans WHERE member_id = ? AND returned_on IS NULL",
            (member_id,)
        ).fetchone()[0]

        if not loans.can_borrow(active_loans):
            return jsonify({"error": "Member already has 3 books on loan"}), 409

        cursor = conn.execute("""
            INSERT INTO loans (book_id, member_id, borrowed_on, due_on)
            VALUES (?, ?, ?, ?)
        """, (book_id, member_id, borrowed_on, due_on))

        loan = conn.execute(
            "SELECT * FROM loans WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()

        conn.commit()
        return jsonify(dict(loan)), 201
    finally:
        conn.close()


# AI-assisted (ChatGPT), checked by me
@app.post("/loans/<int:loan_id>/return")
def return_book(loan_id):
    if not valid_api_key():
        return jsonify({"error": "Invalid or missing API key"}), 401

    if not 1 <= loan_id <= 2**63 - 1:
        return jsonify({"error": "Loan not found"}), 404

    if not request.get_data():
        data = {}
    else:
        if not request.is_json:
            return jsonify({"error": "Request body must be JSON"}), 400
        try:
            data = app.json.loads(request.get_data())
        except ValueError:
            return jsonify({"error": "Request body must be JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    returned_on = data.get("returned_on", date.today().isoformat())

    try:
        if date.fromisoformat(returned_on).isoformat() != returned_on:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({
            "error": "Validation failed",
            "details": {"returned_on": "Must be a valid YYYY-MM-DD date"}
        }), 400

    conn = get_db()
    try:
        conn.execute("BEGIN IMMEDIATE")

        loan = conn.execute(
            "SELECT * FROM loans WHERE id = ?", (loan_id,)
        ).fetchone()

        if loan is None:
            return jsonify({"error": "Loan not found"}), 404

        if loan["returned_on"] is not None:
            return jsonify({"error": "Loan already returned"}), 409

        if returned_on < loan["borrowed_on"]:
            return jsonify({
                "error": "Validation failed",
                "details": {
                    "returned_on": "Cannot be before the borrowing date"
                }
            }), 400

        fine = loans.calculate_fine(loan["due_on"], returned_on)

        conn.execute("""
            UPDATE loans
            SET returned_on = ?, fine = ?
            WHERE id = ?
        """, (returned_on, fine, loan_id))

        updated = conn.execute(
            "SELECT * FROM loans WHERE id = ?", (loan_id,)
        ).fetchone()

        conn.commit()
        return jsonify(dict(updated))
    finally:
        conn.close()


# AI-assisted (ChatGPT), checked by me
@app.get("/members/<int:member_id>/summary")
def get_member_summary(member_id):
    if not 1 <= member_id <= 2**63 - 1:
        return jsonify({"error": "Member not found"}), 404

    today = request.args.get("today", date.today().isoformat())

    try:
        if date.fromisoformat(today).isoformat() != today:
            raise ValueError
    except ValueError:
        return jsonify({
            "error": "Validation failed",
            "details": {"today": "Must be a valid YYYY-MM-DD date"}
        }), 400

    conn = get_db()
    try:
        member = conn.execute(
            "SELECT id, name FROM members WHERE id = ?", (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        records = conn.execute("""
            SELECT due_on, returned_on, fine
            FROM loans
            WHERE member_id = ?
        """, (member_id,)).fetchall()

        summary = loans.member_summary(
            [dict(record) for record in records], today
        )

        return jsonify({
            "member_id": member["id"],
            "name": member["name"],
            **summary
        })
    finally:
        conn.close()


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_db()

    app.run(host="127.0.0.1", port=5000, debug=False)
