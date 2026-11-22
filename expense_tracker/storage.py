import sqlite3
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent.parent / "expenses.db"

def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def create_expense(expense_data):
    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO expenses (description, category, amount)
        VALUES (?, ?, ?)
    """, (
        expense_data.description,
        expense_data.category,
        expense_data.amount
    ))

    connection.commit()

    expense_id = cursor.lastrowid

    connection.close()

    return {
        "id": expense_id,
        "description": expense_data.description,
        "category": expense_data.category,
        "amount": expense_data.amount
    }
def get_all_expenses():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM expenses"
    ).fetchall()

    connection.close()

    return [dict(row) for row in rows]
def get_expense(expense_id):
    connection = get_connection()

    row = connection.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (expense_id,)
    ).fetchone()

    connection.close()

    if row is None:
        return None
    return dict(row)

def update_expense(expense_id, expense_data):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE expenses
        SET description = ?, category = ?, amount = ?
        WHERE id = ?
    """, (
        expense_data.description,
        expense_data.category,
        expense_data.amount,
        expense_id
    ))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    if not updated:
        return None

    return get_expense(expense_id)

def patch_expense(expense_id, update_data):
    if not update_data:
        return get_expense(expense_id)

    connection = get_connection()

    fields = ", ".join(
        f"{key} = ?" for key in update_data
    )

    values = list(update_data.values())
    values.append(expense_id)

    cursor = connection.execute(
        f"UPDATE expenses SET {fields} WHERE id = ?",
        values
    )

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    if not updated:
        return None

    return get_expense(expense_id)

def delete_expense(expense_id):
    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted
'''
def save_expenses(expenses):
    with open(EXPENSES_FILE, "w") as file:
        json.dump(expenses, file, indent=4)


def load_expenses():
    try:
        with open(EXPENSES_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []'''