# Kalvi Reading Room - Library API

A library management REST API developed for the JRBA Back-end Developer assessment using Flask, SQLite and pytest.

The API manages books, borrowing, returns, available copies, overdue loans and fines.

## Setup

Python 3.10 or newer is required.

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

On Windows, activate the environment using `.venv\Scripts\activate`.

## Run the Application

    python app.py

The API runs at http://127.0.0.1:5000.

On the first run, the database is created using schema.sql and seed.sql.

## API Endpoints

| Method | Path | Description | Success |
|---|---|---|---|
| GET | `/health` | Check API status | 200 |
| GET | `/books` | List books with category and search filters | 200 |
| GET | `/books/<id>` | Get book details and availability | 200 |
| POST | `/books` | Create a book | 201 |
| PUT | `/books/<id>` | Update a book | 200 |
| DELETE | `/books/<id>` | Delete a book without loan records | 204 |
| POST | `/loans` | Borrow a book | 201 |
| POST | `/loans/<id>/return` | Return a book and calculate the fine | 200 |
| GET | `/members/<id>/summary` | View a member's loan summary | 200 |

## Authentication

POST, PUT and DELETE endpoints require the X-API-Key header.

The default development key is `kalvi-dev-key`.

The database path and API key can be configured using the LIBRARY_DB and LIBRARY_API_KEY environment variables.

## Loan Rules

- Books are lent for 14 days.
- Late returns cost Rs. 2 per day.
- The maximum fine is Rs. 100 per loan.
- A member can hold up to three books at a time.
- An unreturned book is overdue after its due date.

## Run Tests

    python -m pytest -v

The test suite uses a separate database and covers loan rules, API endpoints, validation, authentication and error handling.

GitHub Actions runs the tests automatically on pushes and pull requests.
