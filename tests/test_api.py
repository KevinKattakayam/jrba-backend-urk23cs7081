import os
import pytest

os.environ["LIBRARY_DB"] = "test_library.db"         # tests use their own database
import app as library_app
import loans

KEY = {"X-API-Key": "kalvi-dev-key"}


@pytest.fixture
def client():
    library_app.init_db()                          # fresh tables + seed data for every test
    return library_app.app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_due_date_is_14_days_later():
    assert loans.due_date("2026-12-06") == "2026-12-20"


def test_days_late():
    assert loans.days_late("2026-11-03", "2026-11-08") == 5
    assert loans.days_late("2026-11-15", "2026-11-14") == 0
    assert loans.days_late("2026-11-15", "2026-11-15") == 0


# AI-assisted (ChatGPT), checked by me
def test_calculate_fine():
    assert loans.calculate_fine("2026-10-01", "2026-11-25") == 100
    assert loans.calculate_fine("2026-11-03", "2026-11-08") == 10
    assert loans.calculate_fine("2026-11-15", "2026-11-14") == 0
    assert loans.calculate_fine("2026-11-15", "2026-11-15") == 0


def test_can_borrow():
    assert loans.can_borrow(2) is True
    assert loans.can_borrow(3) is False
    assert loans.can_borrow(4) is False


# AI-assisted (ChatGPT), checked by me
def test_is_overdue():
    assert loans.is_overdue("2026-11-24", None, "2026-12-06") is True
    assert loans.is_overdue("2026-12-06", None, "2026-12-06") is False
    assert loans.is_overdue("2026-12-07", None, "2026-12-06") is False
    assert loans.is_overdue("2026-11-24", "2026-11-25", "2026-12-06") is False


# AI-assisted (ChatGPT), checked by me
def test_member_summary():
    records = [
        {"due_on": "2026-11-24", "returned_on": None, "fine": 0},
        {"due_on": "2026-12-09", "returned_on": None, "fine": 0},
        {"due_on": "2026-11-03", "returned_on": "2026-11-08", "fine": 10},
    ]

    assert loans.member_summary(records, "2026-12-06") == {
        "active_loans": 2,
        "overdue_loans": 1,
        "total_fine": 10
    }


# AI-assisted (ChatGPT), checked by me
def test_borrow_book(client):
    response = client.post("/loans", headers=KEY, json={
        "book_id": 6,
        "member_id": 4,
        "borrowed_on": "2026-12-06"
    })

    assert response.status_code == 201
    assert response.get_json() == {
        "id": 9,
        "book_id": 6,
        "member_id": 4,
        "borrowed_on": "2026-12-06",
        "due_on": "2026-12-20",
        "returned_on": None,
        "fine": 0
    }

    assert client.get("/books/6").get_json()["available"] == 2


# AI-assisted (ChatGPT), checked by me
def test_borrow_unavailable_book(client):
    response = client.post("/loans", headers=KEY, json={
        "book_id": 7,
        "member_id": 4,
        "borrowed_on": "2026-12-06"
    })

    assert response.status_code == 409
    assert response.get_json() == {"error": "No copies available"}


# AI-assisted (ChatGPT), checked by me
def test_member_borrowing_limit(client):
    for book_id in (3, 5):
        response = client.post("/loans", headers=KEY, json={
            "book_id": book_id,
            "member_id": 1,
            "borrowed_on": "2026-12-06"
        })
        assert response.status_code == 201

    response = client.post("/loans", headers=KEY, json={
        "book_id": 9,
        "member_id": 1,
        "borrowed_on": "2026-12-06"
    })

    assert response.status_code == 409
    assert response.get_json() == {
        "error": "Member already has 3 books on loan"
    }


# AI-assisted (ChatGPT), checked by me
def test_borrow_missing_book_or_member(client):
    response = client.post("/loans", headers=KEY, json={
        "book_id": 99, "member_id": 1
    })
    assert response.status_code == 404
    assert response.get_json() == {"error": "Book not found"}

    response = client.post("/loans", headers=KEY, json={
        "book_id": 1, "member_id": 99
    })
    assert response.status_code == 404
    assert response.get_json() == {"error": "Member not found"}


# AI-assisted (ChatGPT), checked by me
def test_borrow_requires_api_key(client):
    response = client.post("/loans", json={
        "book_id": 6,
        "member_id": 4
    })

    assert response.status_code == 401
    assert response.get_json() == {
        "error": "Invalid or missing API key"
    }


# AI-assisted (ChatGPT), checked by me
def test_borrow_invalid_input(client):
    response = client.post("/loans", headers=KEY, json={
        "book_id": True,
        "member_id": "4",
        "borrowed_on": "2026-02-30"
    })

    assert response.status_code == 400
    assert set(response.get_json()["details"]) == {
        "book_id", "member_id", "borrowed_on"
    }


# AI-assisted (ChatGPT), checked by me
@pytest.mark.parametrize("field", ["book_id", "member_id"])
def test_borrow_oversized_id(client, field):
    data = {"book_id": 6, "member_id": 4}
    data[field] = 2**63
    response = client.post("/loans", headers=KEY, json=data)
    assert response.status_code == 400
    assert field in response.get_json()["details"]


# AI-assisted (ChatGPT), checked by me
@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
@pytest.mark.parametrize("book_id", [2**63, 2**100])
def test_oversized_book_url_id(client, method, book_id):
    response = client.open(
        f"/books/{book_id}", method=method, headers=KEY
    )
    assert response.status_code == 404
    assert response.get_json() == {"error": "Book not found"}
