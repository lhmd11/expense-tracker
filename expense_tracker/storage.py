import logging
import sqlite3
from contextlib import contextmanager
import psycopg
from psycopg.rows import dict_row

from expense_tracker.config import DATABASE_FILE, DATABASE_URL

logger = logging.getLogger(__name__)


def get_connection():
    if DATABASE_URL:
        return psycopg.connect(
            DATABASE_URL,
            row_factory=dict_row
        )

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
        if DATABASE_URL:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    description TEXT NOT NULL CHECK (length(trim(description)) > 0),
                    category TEXT NOT NULL CHECK (length(trim(category)) > 0),
                    amount DOUBLE PRECISION NOT NULL CHECK (amount > 0)
                )
            """)
        else:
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
            if DATABASE_URL:
                cursor = connection.execute("""
                    INSERT INTO expenses (description, category, amount)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (
                    expense_data.description,
                    expense_data.category,
                    expense_data.amount
                ))
                expense_id = cursor.fetchone()["id"]

            else:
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
        count_row = connection.execute(
            "SELECT COUNT(*) AS total FROM expenses"
        ).fetchone()

        total = count_row["total"] if DATABASE_URL else count_row[0]

        if DATABASE_URL:
            rows = connection.execute(
                """
                SELECT * FROM expenses
                ORDER BY id
                LIMIT %s OFFSET %s
                """,
                (limit, offset)
            ).fetchall()
        else:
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
        if DATABASE_URL:
            row = connection.execute(
                "SELECT * FROM expenses WHERE id = %s",
                (expense_id,)
            ).fetchone()
        else:
            row = connection.execute(
                "SELECT * FROM expenses WHERE id = ?",
                (expense_id,)
            ).fetchone()

        if row is None:
            return None

        return dict(row)

def update_expense(expense_id, expense_data):
    with get_connection_context() as connection:
        if DATABASE_URL:
            cursor = connection.execute("""
                UPDATE expenses
                SET description = %s, category = %s, amount = %s
                WHERE id = %s
            """, (
                expense_data.description,
                expense_data.category,
                expense_data.amount,
                expense_id
            ))
        else:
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

    placeholder = "%s" if DATABASE_URL else "?"

    with get_connection_context() as connection:
        fields = ", ".join(
            f"{key} = {placeholder}" for key in update_data
        )

        values = list(update_data.values())
        values.append(expense_id)

        cursor = connection.execute(
            f"UPDATE expenses SET {fields} WHERE id = {placeholder}",
            values
        )

        updated = cursor.rowcount > 0

    if not updated:
        return None

    return get_expense(expense_id)

def delete_expense(expense_id):
    placeholder = "%s" if DATABASE_URL else "?"

    with get_connection_context() as connection:
        cursor = connection.execute(
            f"DELETE FROM expenses WHERE id = {placeholder}",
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
