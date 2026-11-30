import pytest
def expense_payload(title):
    return {
        "title": title,
        "amount": 10.0,
        "expense_date": "2026-10-12",
        "category_id": 1,
        "notes": None,
    }


def test_cashier_sees_own_expenses_owner_sees_all(client, auth_headers):
    cashier = auth_headers("cashier")
    owner = auth_headers("owner")

    res = client.post("/api/expenses", json=expense_payload("Cashier expense"), headers=cashier)
    assert res.status_code == 201, res.get_json()

    res = client.post("/api/expenses", json=expense_payload("Owner expense"), headers=owner)
    assert res.status_code == 201, res.get_json()

    cashier_list = client.get("/api/expenses", headers=cashier)
    assert cashier_list.status_code == 200
    assert {e["title"] for e in cashier_list.get_json()} == {"Cashier expense"}

    owner_list = client.get("/api/expenses", headers=owner)
    assert owner_list.status_code == 200
    assert {e["title"] for e in owner_list.get_json()} == {"Cashier expense", "Owner expense"}

@pytest.mark.parametrize("bad_date", ["banana", "12/10/2026", "2026-13-45"])
def test_create_expense_rejects_invalid_date(client, auth_headers, bad_date):
    owner = auth_headers("owner")
    payload = {**expense_payload("Bad date expense"), "expense_date": bad_date}

    res = client.post("/api/expenses", json=payload, headers=owner)

    assert res.status_code == 400
    assert "YYYY-MM-DD" in res.get_json()["error"]
