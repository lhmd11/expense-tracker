import logging
logger = logging.getLogger(__name__)

from contextlib import contextmanager
import sqlite3
from expense_tracker.config import DATABASE_FILE


def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection

@contextmanager
def get_connection_context():
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception :
        # Roll back the transaction if an error occurs
        connection.rollback()
        raise
    
    finally:
        
        connection.close()



def initialize_database():
    with get_connection_context() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL CHECK (length(trim(description)) > 0),
                category TEXT NOT NULL CHECK (length(trim(category)) > 0),
                amount REAL NOT NULL CHECK (amount > 0)
            )
        """)
       

def create_expense(expense_data):
    try:
        with get_connection_context() as connection:
            cursor = connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, (
                expense_data.description,
                expense_data.category,
                expense_data.amount
            ))

        expense_id = cursor.lastrowid

        result = {
            "id": expense_id,
            "description": expense_data.description,
            "category": expense_data.category,
            "amount": expense_data.amount
        }
    except Exception:
        logger.error(
            "Failed to create expense",
            extra={
                "event": "expense_create",
                "outcome": "error"
            }
        )
        raise

    logger.info(
        "Expense created successfully",
        extra={
            "event": "expense_create",
            "outcome": "success",
            "expense_id": expense_id
        }
    )

    return result

def get_all_expenses(limit=10, offset=0):
    with get_connection_context() as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM expenses"
        ).fetchone()[0]

        rows = connection.execute(
            """
            SELECT * FROM expenses
            ORDER BY id
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        ).fetchall()

        return {
            "items": [dict(row) for row in rows],
            "total": total
        }
        
def get_expense(expense_id):
    with get_connection_context() as connection:
        row = connection.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)

def update_expense(expense_id, expense_data):
    with get_connection_context() as connection:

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

      

        updated = cursor.rowcount > 0

    if not updated:
        return None

    return get_expense(expense_id)

def patch_expense(expense_id, update_data):
    if not update_data:
        return get_expense(expense_id)

    with get_connection_context() as connection:

        fields = ", ".join(
            f"{key} = ?" for key in update_data
        )

        values = list(update_data.values())
        values.append(expense_id)

        cursor = connection.execute(
            f"UPDATE expenses SET {fields} WHERE id = ?",
            values
        )

  

        updated = cursor.rowcount > 0

    if not updated:
        return None

    return get_expense(expense_id)

def delete_expense(expense_id):
    with get_connection_context() as connection:

        cursor = connection.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )


        deleted = cursor.rowcount > 0

    if deleted:
        logger.info(
              "Expense deleted successfully",
             extra={
                    "event": "expense_delete",
                    "outcome": "success",
                    "expense_id": expense_id
                }
        )
    else:
        logger.warning(
            "Expense not found for deletion",
            extra={
                     "event": "expense_delete",
                     "outcome": "not_found",
                    "expense_id": expense_id
                    }
        )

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
