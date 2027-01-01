import uuid

from fastapi import Depends
from sqlalchemy import select

from app.dependencies import get_current_user
from app.main import app
from app.models import User
from sqlalchemy.orm import Query


@app.get("/test-user")
def current_user_route(user: User = Depends(get_current_user)):
    return {"id": user.id, "browser_id": user.browser_id}


def test_missing_id(client):
    response = client.get("/test-user")
    assert response.status_code == 422


def test_invalid_id(client):
    response = client.get("/test-user", headers={"X-Client-ID": "not-a-uuid"})
    assert response.status_code == 422


def test_same_id_reuses_one_user(client, test_db):
    browser_id = str(uuid.uuid4())

    first = client.get("/test-user", headers={"X-Client-ID": browser_id})
    second = client.get("/test-user", headers={"X-Client-ID": browser_id})

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]

    with test_db() as db:
        assert db.scalar(select(User).where(User.browser_id == browser_id)) is not None
        assert db.scalar(select(User).where(User.browser_id == browser_id)).id == first.json()["id"]


def test_different_ids_create_different_users(client, test_db):
    first_id = str(uuid.uuid4())
    second_id = str(uuid.uuid4())

    first = client.get("/test-user", headers={"X-Client-ID": first_id})
    second = client.get("/test-user", headers={"X-Client-ID": second_id})

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] != second.json()["id"]

    with test_db() as db:
        users = db.scalars(select(User)).all()
        assert len(users) == 2

def test_user_created_by_another_request(client, test_db, monkeypatch):
    browser_id = str(uuid.uuid4())
    with test_db() as db:
        db.add(User(browser_id=browser_id))
        db.commit()

    real_first = Query.first
    calls = []

    def first_lookup_misses(query):
        calls.append(1)
        return None if len(calls) == 1 else real_first(query)

    monkeypatch.setattr(Query, "first", first_lookup_misses)
    response = client.get("/test-user", headers={"X-Client-ID": browser_id})

    assert response.status_code == 200
    with test_db() as db:
        assert len(db.scalars(select(User)).all()) == 1