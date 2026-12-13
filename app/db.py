import os
import sqlite3
from contextlib import closing

_SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
);
CREATE TABLE IF NOT EXISTS members (
    group_id INTEGER,
    name TEXT,
    position INTEGER
);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER,
    payer TEXT,
    amount TEXT,
    description TEXT
);
CREATE TABLE IF NOT EXISTS expense_shares (
    expense_id INTEGER,
    name TEXT,
    position INTEGER
);
"""


def get_conn():
    path = os.getenv("SPLITBILL_DB", os.getenv("DB_PATH", "splitbill.db"))
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(_SCHEMA)
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def insert_group(name, participants):
    with closing(get_conn()) as conn, conn:
        group_id = conn.execute("INSERT INTO groups (name) VALUES (?)", (name,)).lastrowid
        conn.executemany(
            "INSERT INTO members (group_id, name, position) VALUES (?, ?, ?)",
            ((group_id, person, index) for index, person in enumerate(participants)),
        )
    return group_id


def get_group(group_id):
    if not 0 < group_id <= 2**63 - 1:
        return None
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT id, name FROM groups WHERE id = ?", (group_id,)).fetchone()
        if row is None:
            return None
        members = conn.execute(
            "SELECT name FROM members WHERE group_id = ? ORDER BY position", (group_id,)
        ).fetchall()
    return {
        "id": row["id"],
        "name": row["name"],
        "participants": [item["name"] for item in members],
    }


def insert_expense(group_id, payer, amount, description, participants):
    with closing(get_conn()) as conn, conn:
        expense_id = conn.execute(
            "INSERT INTO expenses (group_id, payer, amount, description) VALUES (?, ?, ?, ?)",
            (group_id, payer, amount, description),
        ).lastrowid
        conn.executemany(
            "INSERT INTO expense_shares (expense_id, name, position) VALUES (?, ?, ?)",
            ((expense_id, person, index) for index, person in enumerate(participants)),
        )
    return expense_id


def list_expenses(group_id):
    expenses = []
    with closing(get_conn()) as conn:
        rows = conn.execute(
            "SELECT id, payer, amount, description FROM expenses WHERE group_id = ? ORDER BY id",
            (group_id,),
        ).fetchall()
        for row in rows:
            shares = conn.execute(
                "SELECT name FROM expense_shares WHERE expense_id = ? ORDER BY position",
                (row["id"],),
            ).fetchall()
            expenses.append({**dict(row), "participants": [share["name"] for share in shares]})
    return expenses
