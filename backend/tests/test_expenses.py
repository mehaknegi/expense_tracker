import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.models import Category


HEADER = {"X-Client-ID": str(uuid.uuid4())}


def seed_category(test_db):
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.commit()
        db.refresh(category)
        return category.id


def test_add_expense_success(client, test_db):
    category_id = seed_category(test_db)
    response = client.post(
        "/expenses",
        headers=HEADER,
        json={"amount": "12.34", "category_id": category_id, "spent_on": "2026-12-31", "note": "Lunch"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["amount_paise"] == 1234
    assert body["category_id"] == category_id
    assert body["spent_on"] == "2026-12-31"
    assert body["note"] == "Lunch"


def test_default_date(client, test_db):
    category_id = seed_category(test_db)
    response = client.post(
        "/expenses",
        headers=HEADER,
        json={"amount": "10", "category_id": category_id},
    )
    assert response.status_code == 201
    assert response.json()["spent_on"] == datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()


def test_amount_zero(client, test_db):
    category_id = seed_category(test_db)
    response = client.post("/expenses", headers=HEADER, json={"amount": "0", "category_id": category_id})
    assert response.status_code == 422


def test_negative_amount(client, test_db):
    category_id = seed_category(test_db)
    response = client.post("/expenses", headers=HEADER, json={"amount": "-1", "category_id": category_id})
    assert response.status_code == 422


def test_three_decimal_amount(client, test_db):
    category_id = seed_category(test_db)
    response = client.post("/expenses", headers=HEADER, json={"amount": "1.001", "category_id": category_id})
    assert response.status_code == 422


def test_over_limit(client, test_db):
    category_id = seed_category(test_db)
    response = client.post("/expenses", headers=HEADER, json={"amount": "100000.01", "category_id": category_id})
    assert response.status_code == 422


def test_future_date(client, test_db):
    category_id = seed_category(test_db)
    future = datetime.now(ZoneInfo("Asia/Kolkata")).date() + timedelta(days=1)
    response = client.post(
        "/expenses",
        headers=HEADER,
        json={"amount": "10", "category_id": category_id, "spent_on": future.isoformat()},
    )
    assert response.status_code == 422


def test_long_note(client, test_db):
    category_id = seed_category(test_db)
    response = client.post(
        "/expenses",
        headers=HEADER,
        json={"amount": "10", "category_id": category_id, "note": "x" * 101},
    )
    assert response.status_code == 422


def test_unknown_category(client):
    response = client.post(
        "/expenses",
        headers=HEADER,
        json={"amount": "10", "category_id": 99999},
    )
    assert response.status_code == 422


def test_missing_client_id(client, test_db):
    category_id = seed_category(test_db)
    response = client.post("/expenses", json={"amount": "10", "category_id": category_id})
    assert response.status_code == 422
