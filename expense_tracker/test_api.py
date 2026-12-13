import logging
import sqlite3
import pytest
from expense_tracker.exceptions import ExpenseNotFoundError
import pytest
from expense_tracker import expenses, storage
from expense_tracker.api_services import get_expense_service
from fastapi.testclient import TestClient
from expense_tracker.api import app
from unittest.mock import patch
from expense_tracker import api_services
from expense_tracker.api_schemas import ExpenseCreate, ExpenseUpdate

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_expense_update_strips_whitespace():
    expense = ExpenseUpdate(
        description="  Lunch  ",
        category="  Food  "
    )

    assert expense.description == "Lunch"
    assert expense.category == "Food"

def test_expense_update_rejects_null_description():
    with pytest.raises(ValueError, match="This field cannot be null"):
        ExpenseUpdate(description=None)


def test_expense_update_rejects_whitespace_category():
    with pytest.raises(ValueError, match="This field cannot be empty"):
        ExpenseUpdate(category="   ")


def test_expense_update_rejects_null_category():
    with pytest.raises(ValueError, match="This field cannot be null"):
        ExpenseUpdate(category=None)


def test_expense_update_rejects_null_amount():
    with pytest.raises(ValueError, match="Amount cannot be null"):
        ExpenseUpdate(amount=None)

def test_expense_create_rejects_whitespace_description():
    with pytest.raises(ValueError, match="Description cannot be empty"):
        ExpenseCreate(
            description="   ",
            category="Food",
            amount=100
        )


def test_expense_create_rejects_whitespace_category():
    with pytest.raises(ValueError, match="Category cannot be empty"):
        ExpenseCreate(
            description="Lunch",
            category="   ",
            amount=100
        )

def test_create_expense_service_calls_storage():
    expense_data = ExpenseCreate(
        description="Lunch",
        category="Food",
        amount=100
    )

    expected_result = {
        "id": 1,
        "description": "Lunch",
        "category": "Food",
        "amount": 100
    }

    with patch(
        "expense_tracker.api_services.storage.create_expense",
        return_value=expected_result
    ) as mock_create:

        result = api_services.create_expense_service(expense_data)

    mock_create.assert_called_once_with(expense_data)
    assert result == expected_result

def test_create_expense_service_propagates_storage_error():
    expense_data = ExpenseCreate(
        description="Lunch",
        category="Food",
        amount=100
    )

    with patch(
        "expense_tracker.api_services.storage.create_expense",
        side_effect=RuntimeError("Database unavailable")
    ) as mock_create:

        with pytest.raises(RuntimeError, match="Database unavailable"):
            api_services.create_expense_service(expense_data)

    mock_create.assert_called_once_with(expense_data)

def test_create_expense_logs_database_failure(caplog):
    from expense_tracker import storage
    import logging

    expense_data = ExpenseCreate(
        description="Lunch",
        category="Food",
        amount=100
    )

    caplog.set_level(logging.ERROR)

    with patch(
        "expense_tracker.storage.get_connection_context",
        side_effect=RuntimeError("Database unavailable")
    ):
        with pytest.raises(RuntimeError):
            storage.create_expense(expense_data)

    record = caplog.records[-1]

    assert "Failed to create expense" in record.message
    assert "Database unavailable" not in caplog.text
    assert record.levelno == logging.ERROR
    assert record.event == "expense_create"
    assert record.outcome == "error"
    assert record.exc_info is None

def test_create_expense():
    response = client.post(
        "/expenses",
        json={
            "description": "Lunch",
            "category": " Food ",
            "amount": 25.50
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["description"] == "Lunch"
    assert data["category"] == "Food"
    assert data["amount"] == 25.50

    saved_expenses = storage.get_all_expenses()

    assert saved_expenses["items"] == [{
        "id": 1,
        "description": "Lunch",
        "category": "Food",
        "amount": 25.5
    }]
    assert saved_expenses["total"] == 1

def test_get_all_expenses():
    sample_expenses = [
        {
            "description": "Coffee",
            "category": "Food",
            "amount": 4.5
        },
        {
            "description": "Book",
            "category": "Education",
            "amount": 15.0
        }
    ]

    for expense in sample_expenses:
        storage.create_expense(
            type("Expense", (), expense)()
        )

    response = client.get("/expenses")

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 2
    assert data["items"][0]["description"] == "Coffee"
    assert data["items"][1]["description"] == "Book"

    assert data["total"] == 2
    assert data["limit"] == 10
    assert data["offset"] == 0
    assert data["has_next"] is False

    # Test pagination
    response = client.get("/expenses?limit=1&offset=0")

    assert response.status_code == 200
    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["description"] == "Coffee"
    assert data["total"] == 2
    assert data["limit"] == 1
    assert data["offset"] == 0
    assert data["has_next"] is True

    data = response.json()

    
    response = client.get("/expenses?limit=1&offset=1")

    assert response.status_code == 200
    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["description"] == "Book"
    assert data["total"] == 2
    assert data["limit"] == 1
    assert data["offset"] == 1
    assert data["has_next"] is False

def test_get_single_expense():
    sample_expenses = [
        {
            "description": "Coffee",
            "category": "Food",
            "amount": 4.5
        },
        {
            "description": "Book",
            "category": "Education",
            "amount": 15.0
        }
    ]

    for expense in sample_expenses:
        storage.create_expense(
            type("Expense", (), expense)()
        )

    response = client.get("/expenses/2")

    assert response.status_code == 200

    data = response.json()

    assert data == {
        "id": 2,
        "description": "Book",
        "category": "Education",
        "amount": 15.0
    }

def test_get_nonexistent_expense():
    response = client.get("/expenses/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Expense not found"
    }


def test_get_expense_service_raises_error_when_missing():
    with pytest.raises(ExpenseNotFoundError, match="Expense not found"):
        get_expense_service(999)

def test_update_expense():
    sample_expense = type(
        "Expense",
        (),
        {
            "description": "Coffee",
            "category": "Food",
            "amount": 4.5
        }
    )()

    storage.create_expense(sample_expense)

    response = client.put(
        "/expenses/1",
        json={
            "description": "Updated Coffee",
            "category": "Food",
            "amount": 6.0
        }
    )

    assert response.status_code == 200

    assert response.json() == {
        "id": 1,
        "description": "Updated Coffee",
        "category": "Food",
        "amount": 6.0
    }

    assert storage.get_expense(1) == response.json()

def test_update_nonexistent_expense():
    response = client.put(
        "/expenses/999",
        json={
            "description": "Updated Coffee",
            "category": "Food",
            "amount": 6.0
        }
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Expense not found"
    }

def test_patch_expense():
    sample_expense = type(
        "Expense",
        (),
        {
            "description": "Coffee",
            "category": "Food",
            "amount": 4.5
        }
    )()

    storage.create_expense(sample_expense)

    response = client.patch(
        "/expenses/1",
        json={
            "amount": 6.0
        }
    )

    assert response.status_code == 200

    assert response.json() == {
        "id": 1,
        "description": "Coffee",
        "category": "Food",
        "amount": 6.0
    }

    assert storage.get_expense(1) == response.json()

def test_patch_nonexistent_expense():
    response = client.patch(
        "/expenses/999",
        json={
            "amount": 6.0
        }
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Expense not found"
    }

def test_delete_expense():
    sample_expense = type(
        "Expense",
        (),
        {
            "description": "Coffee",
            "category": "Food",
            "amount": 4.5
        }
    )()

    storage.create_expense(sample_expense)

    response = client.delete("/expenses/1")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Expense deleted successfully"
    }

    assert storage.get_expense(1) is None

def test_delete_nonexistent_expense():
    response = client.delete("/expenses/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Expense not found"
    }

def test_get_all_expenses_when_empty():
    response = client.get("/expenses")

    assert response.status_code == 200
    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0
    assert data["has_next"] is False

def test_transaction_rollback():
    with pytest.raises(Exception):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("Rollback Test", "Testing", 10))

            raise Exception("Simulated database failure")

    expenses = storage.get_all_expenses()

    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_database_rejects_negative_amount():
    with pytest.raises(sqlite3.IntegrityError):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("Negative Amount Test", "Testing", -50))
    expenses = storage.get_all_expenses()

    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_database_rejects_zero_amount():
    with pytest.raises(sqlite3.IntegrityError):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("Invalid Expense", "Testing", 0))

    expenses = storage.get_all_expenses()
    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_database_rejects_null_amount():
    with pytest.raises(sqlite3.IntegrityError):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("Invalid Expense", "Testing", None))

    expenses = storage.get_all_expenses()

    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_database_rejects_whitespace_description():
    with pytest.raises(sqlite3.IntegrityError):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("   ", "Testing", 10))

    expenses = storage.get_all_expenses()

    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_database_rejects_whitespace_category():
    with pytest.raises(sqlite3.IntegrityError):
        with storage.get_connection_context() as connection:
            connection.execute("""
                INSERT INTO expenses (description, category, amount)
                VALUES (?, ?, ?)
            """, ("Test Expense", "   ", 10))

    expenses = storage.get_all_expenses()
    assert expenses["items"] == []
    assert expenses["total"] == 0

def test_no_unnecessary_indexes_are_created():
    with storage.get_connection_context() as connection:
        indexes = connection.execute(
            "PRAGMA index_list('expenses')"
        ).fetchall()

    index_names = [index["name"] for index in indexes]

    assert "idx_expenses_category" not in index_names
    assert "idx_expenses_category_amount" not in index_names
    assert "idx_expenses_amount_category" not in index_names

def test_invalid_pagination_parameters():
    invalid_urls = [
        "/expenses?limit=0",
        "/expenses?limit=-1",
        "/expenses?limit=101",
        "/expenses?offset=-1"
    ]

    for url in invalid_urls:
        response = client.get(url)
        assert response.status_code == 422
def test_app_lifespan_initializes_database():
    with patch(
        "expense_tracker.api.initialize_database"
    ) as mock_initialize:
        with TestClient(app):
            mock_initialize.assert_called_once()

def test_patch_expense_with_empty_data_returns_existing_expense():
    expense = storage.create_expense(
        ExpenseCreate(
            description="Lunch",
            category="Food",
            amount=100
        )
    )

    result = storage.patch_expense(expense["id"], {})

    assert result == expense

def test_delete_nonexistent_expense_logs_warning(caplog):
    import logging

    caplog.set_level(logging.WARNING)

    result = storage.delete_expense(9999)

    assert result is False
    assert "Expense not found for deletion" in caplog.text
    assert caplog.records[-1].levelno == logging.WARNING

import json
import logging

from expense_tracker.logging_config import JsonFormatter


def test_json_formatter_includes_structured_fields():
    formatter = JsonFormatter()

    record = logging.LogRecord(
        name="expense_tracker.storage",
        level=logging.WARNING,
        pathname="storage.py",
        lineno=10,
        msg="Expense not found for deletion",
        args=(),
        exc_info=None,
    )

    record.event = "expense_delete"
    record.outcome = "not_found"
    record.expense_id = 9999

    result = json.loads(formatter.format(record))

    assert result["level"] == "WARNING"
    assert result["event"] == "expense_delete"
    assert result["outcome"] == "not_found"
    assert result["expense_id"] == 9999

def test_create_expense_logs_exception(caplog):
    caplog.set_level(logging.ERROR)

    expense_data = ExpenseCreate(
        description="Test expense",
        category="Testing",
        amount=10
    )

    with patch(
        "expense_tracker.storage.get_connection_context",
        side_effect=sqlite3.OperationalError(
            "Database failed: password=Secret123"
        )
    ):
        with pytest.raises(sqlite3.OperationalError):
            storage.create_expense(expense_data)

    record = caplog.records[-1]

    assert record.levelno == logging.ERROR
    assert record.event == "expense_create"
    assert record.outcome == "error"
    assert record.exc_info is None
    assert "Secret123" not in caplog.text