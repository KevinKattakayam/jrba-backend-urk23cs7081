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


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_db()

    app.run(host="127.0.0.1", port=5000, debug=False)
