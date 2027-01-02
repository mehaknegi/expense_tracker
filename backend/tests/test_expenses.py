import uuid
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app.models import Category, Expense, User

HEADER = {"X-Client-ID": str(uuid.uuid4())}


def seed_category(test_db):
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.commit()
        db.refresh(category)
        return category.id


def seed_user(test_db, browser_id):
    with test_db() as db:
        user = User(browser_id=browser_id)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user.id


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


def test_list_empty(client):
    response = client.get("/expenses", headers={"X-Client-ID": str(uuid.uuid4())})
    assert response.status_code == 200
    assert response.json() == []


def test_list_order(client, test_db):
    browser_id = str(uuid.uuid4())
    user_id = seed_user(test_db, browser_id)
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.flush()
        db.add_all([
            Expense(user_id=user_id, category_id=category.id, amount_paise=100,
                    spent_on=date(2026, 12, 30), created_at=datetime(2026, 12, 31, 10, tzinfo=timezone.utc)),
            Expense(user_id=user_id, category_id=category.id, amount_paise=200,
                    spent_on=date(2027, 1, 1), created_at=datetime(2027, 1, 1, 9, tzinfo=timezone.utc)),
            Expense(user_id=user_id, category_id=category.id, amount_paise=300,
                    spent_on=date(2027, 1, 1), created_at=datetime(2027, 1, 1, 11, tzinfo=timezone.utc)),
        ])
        db.commit()

    response = client.get("/expenses", headers={"X-Client-ID": browser_id})
    assert response.status_code == 200
    body = response.json()
    assert [item["amount_paise"] for item in body] == [300, 200, 100]


def test_deleted_rows_hidden(client, test_db):
    browser_id = str(uuid.uuid4())
    user_id = seed_user(test_db, browser_id)
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.flush()
        db.add_all([
            Expense(user_id=user_id, category_id=category.id, amount_paise=100,
                    spent_on=date(2027, 1, 1)),
            Expense(user_id=user_id, category_id=category.id, amount_paise=200,
                    spent_on=date(2027, 1, 1), deleted_at=datetime.now(timezone.utc)),
        ])
        db.commit()

    response = client.get("/expenses", headers={"X-Client-ID": browser_id})
    assert response.status_code == 200
    assert [item["amount_paise"] for item in response.json()] == [100]


def test_user_isolation(client, test_db):
    first_id = str(uuid.uuid4())
    second_id = str(uuid.uuid4())
    first_user = seed_user(test_db, first_id)
    second_user = seed_user(test_db, second_id)
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.flush()
        db.add_all([
            Expense(user_id=first_user, category_id=category.id, amount_paise=111,
                    spent_on=date(2027, 1, 1)),
            Expense(user_id=second_user, category_id=category.id, amount_paise=222,
                    spent_on=date(2027, 1, 1)),
        ])
        db.commit()

    response = client.get("/expenses", headers={"X-Client-ID": first_id})
    assert response.status_code == 200
    assert [item["amount_paise"] for item in response.json()] == [111]
