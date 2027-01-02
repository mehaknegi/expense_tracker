import uuid

from app.models import Category


def make_expense(client, test_db):
    with test_db() as db:
        category = Category(name="Food")
        db.add(category)
        db.commit()
        category_id = category.id
    headers = {"X-Client-ID": str(uuid.uuid4())}
    data = {"amount": "10", "category_id": category_id, "spent_on": "2027-01-01"}
    expense_id = client.post("/expenses", headers=headers, json=data).json()["id"]
    return headers, data, f"/expenses/{expense_id}"


def test_edit(client, test_db):
    headers, data, url = make_expense(client, test_db)
    response = client.put(url, headers=headers, json={**data, "amount": "25.50"})
    assert response.status_code == 200
    assert response.json()["amount_paise"] == 2550


def test_edit_rejects_zero(client, test_db):
    headers, data, url = make_expense(client, test_db)
    response = client.put(url, headers=headers, json={**data, "amount": "0"})
    assert response.status_code == 422


def test_delete_hides_expense(client, test_db):
    headers, _, url = make_expense(client, test_db)
    assert client.delete(url, headers=headers).status_code == 204
    assert client.get("/expenses", headers=headers).json() == []
    assert client.delete(url, headers=headers).status_code == 404


def test_restore(client, test_db):
    headers, _, url = make_expense(client, test_db)
    client.delete(url, headers=headers)
    assert client.post(f"{url}/restore", headers=headers).status_code == 200
    assert len(client.get("/expenses", headers=headers).json()) == 1


def test_other_user_gets_404(client, test_db):
    _, data, url = make_expense(client, test_db)
    other = {"X-Client-ID": str(uuid.uuid4())}
    assert client.put(url, headers=other, json=data).status_code == 404
    assert client.delete(url, headers=other).status_code == 404
    assert client.post(f"{url}/restore", headers=other).status_code == 404