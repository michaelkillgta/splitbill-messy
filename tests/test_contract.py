import sqlite3
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from app.db import insert_expense
from app.main import create_app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "splitbill.db"
    monkeypatch.setenv("SPLITBILL_DB", str(path))
    return path


@pytest.fixture
def client(db_path):
    with TestClient(create_app()) as test_client:
        yield test_client


@pytest.fixture
def group_url(client):
    response = client.post("/groups", json={"name": "Dinner", "participants": ["Rhea", "Dev", "Asha"]})
    assert response.status_code == 201
    return f"/groups/{response.json()['id']}"


@pytest.mark.parametrize(
    ("participant_fields", "expected_shares"),
    [
        ({}, {"Rhea": "34.00", "Dev": "33.00"}),
        ({"participants": ["Dev", "Rhea", "Asha"]}, {"Dev": "34.00", "Rhea": "33.00"}),
    ],
    ids=["group-order", "expense-order"],
)
def test_remainder_follows_participant_order(client, group_url, participant_fields, expected_shares):
    expense = {"payer": "Asha", "amount": "100.00", "description": "dinner", **participant_fields}
    assert client.post(f"{group_url}/expenses", json=expense).status_code == 201

    response = client.get(f"{group_url}/settlement")
    assert response.status_code == 200
    transfers = response.json()["transfers"]
    assert len(transfers) == len(expected_shares)
    assert {transfer["to"] for transfer in transfers} == {"Asha"}
    assert {transfer["from"]: transfer["amount"] for transfer in transfers} == expected_shares


def test_expenses_net_across_creditors(client, group_url):
    expenses = [
        {"payer": "Asha", "amount": "60.00", "participants": ["Dev", "Rhea"]},
        {"payer": "Rhea", "amount": "50.00", "participants": ["Dev"]},
    ]
    for expense in expenses:
        assert client.post(f"{group_url}/expenses", json={"description": "dinner", **expense}).status_code == 201

    transfers = client.get(f"{group_url}/settlement").json()["transfers"]
    assert len(transfers) == 2
    assert {t["from"] for t in transfers} == {"Dev"}
    assert {t["to"]: t["amount"] for t in transfers} == {"Asha": "60.00", "Rhea": "20.00"}


def test_self_payment_has_no_transfer(client, group_url):
    expense = {"payer": "Asha", "amount": "100.00", "description": "dinner", "participants": ["Asha"]}
    assert client.post(f"{group_url}/expenses", json=expense).status_code == 201
    assert client.get(f"{group_url}/settlement").json() == {"transfers": []}
    assert client.get(f"{group_url}/summary").json() == {"summary": "Dinner is settled"}


def _stored_expense_rows(db_path):
    with closing(sqlite3.connect(db_path)) as conn:
        expenses = conn.execute("SELECT * FROM expenses ORDER BY id").fetchall()
        shares = conn.execute("SELECT * FROM expense_shares ORDER BY expense_id, position").fetchall()
    return expenses, shares


@pytest.mark.parametrize("amount", ["100.50", "0.00", "-1.00", "100", "NaN", "Infinity", 100, True, None])
def test_rejects_invalid_amounts_without_recording_expense(client, group_url, db_path, amount):
    expense = {"payer": "Asha", "amount": amount, "description": "dinner"}
    response = client.post(f"{group_url}/expenses", json=expense)
    assert response.status_code in (400, 422)
    assert _stored_expense_rows(db_path) == ([], [])


@pytest.mark.parametrize(
    "fields",
    [
        {"payer": "Mina"},
        {"participants": ["Mina"]},
        {"participants": []},
        {"participants": None},
        {"participants": ["Dev", "Dev"]},
    ],
)
def test_rejects_invalid_expense_members(client, group_url, fields):
    expense = {"payer": "Asha", "amount": "100.00", "description": "dinner", **fields}
    assert client.post(f"{group_url}/expenses", json=expense).status_code in (400, 422)


@pytest.mark.parametrize(
    "group",
    [
        {"name": " ", "participants": ["Dev"]},
        {"name": "Trip", "participants": [" "]},
        {"name": "Trip", "participants": []},
        {"name": "Trip", "participants": ["Dev", "Dev"]},
    ],
)
def test_rejects_invalid_groups(client, group):
    assert client.post("/groups", json=group).status_code in (400, 422)


def test_expense_description_defaults_to_empty_and_rejects_nontext(client, group_url):
    expense = {"payer": "Asha", "amount": "10.00"}
    url = f"{group_url}/expenses"
    created = client.post(url, json=expense)
    assert created.status_code == 201
    assert created.json()["description"] == ""

    invalid = client.post(url, json={**expense, "description": 123})
    assert invalid.status_code == 422
    assert invalid.json()["detail"] == "Description must be a string"


def test_summary_displays_payment_with_configured_currency(client, group_url, monkeypatch):
    monkeypatch.setenv("CURRENCY", "INR")
    expense = {"payer": "Asha", "amount": "10.00", "description": "dinner", "participants": ["Dev"]}
    assert client.post(f"{group_url}/expenses", json=expense).status_code == 201

    response = client.get(f"{group_url}/summary")
    assert response.status_code == 200
    assert response.json() == {"summary": "Dinner | Dev pays Asha INR 10.00"}


def test_missing_group_returns_404(client):
    for suffix in ("", "/settlement", "/summary"):
        assert client.get(f"/groups/999{suffix}").status_code == 404
    expense = {"payer": "Asha", "amount": "100.00", "description": "dinner"}
    assert client.post("/groups/999/expenses", json=expense).status_code == 404
    assert client.get(f"/groups/{2**63}").status_code == 404


def test_names_round_trip_and_can_be_used_in_expenses(client):
    group = {"name": "O'Brien's dinner", "participants": ["O'Brien", " Dev "]}
    created = client.post("/groups", json=group)
    assert created.status_code == 201
    group_url = f"/groups/{created.json()['id']}"
    assert client.get(group_url).json() == {"id": created.json()["id"], **group}

    expense = {"payer": "O'Brien", "amount": "10.00", "description": "Dinner's bill"}
    assert client.post(f"{group_url}/expenses", json=expense).status_code == 201
    assert client.get(f"{group_url}/settlement").json() == {
        "transfers": [{"from": " Dev ", "to": "O'Brien", "amount": "5.00"}]
    }


def test_existing_fractional_expense_can_still_be_settled(client, group_url):
    group_id = int(group_url.rsplit("/", 1)[-1])
    insert_expense(group_id, "Asha", "100.01", "old dinner", ["Rhea", "Dev", "Asha"])

    transfers = client.get(f"{group_url}/settlement").json()["transfers"]
    assert len(transfers) == 2
    assert {t["to"] for t in transfers} == {"Asha"}
    assert {t["from"]: t["amount"] for t in transfers} == {"Rhea": "33.34", "Dev": "33.34"}


def test_invalid_legacy_amount_requires_repair(client, group_url, db_path):
    group_id = int(group_url.rsplit("/", 1)[-1])
    insert_expense(group_id, "Asha", "10.00", "dinner", ["Dev"])
    expense_id = insert_expense(group_id, "Asha", "", "old dinner", ["Dev"])

    for endpoint in ("settlement", "summary"):
        response = client.get(f"{group_url}/{endpoint}")
        assert response.status_code == 409
        assert response.json()["detail"]["expense_id"] == expense_id

    with closing(sqlite3.connect(db_path)) as conn, conn:
        repaired = conn.execute(
            "UPDATE expenses SET amount = ? WHERE id = ? AND amount = ?", ("2.00", expense_id, "")
        )
        assert repaired.rowcount == 1

    assert client.get(f"{group_url}/settlement").json() == {
        "transfers": [{"from": "Dev", "to": "Asha", "amount": "12.00"}]
    }


def test_expense_and_shares_roll_back_together(group_url, db_path):
    group_id = int(group_url.rsplit("/", 1)[-1])
    insert_expense(group_id, "Asha", "5.00", "existing expense", ["Dev"])
    original_rows = _stored_expense_rows(db_path)
    with pytest.raises(sqlite3.ProgrammingError):
        insert_expense(group_id, "Asha", "10.00", "dinner", ["Rhea", object()])

    assert _stored_expense_rows(db_path) == original_rows
