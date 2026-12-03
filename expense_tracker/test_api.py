import sqlite3
import pytest
from expense_tracker.exceptions import ExpenseNotFoundError
import pytest
from expense_tracker import expenses, storage
from expense_tracker.api_services import get_expense_service
from fastapi.testclient import TestClient
from expense_tracker.api import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def use_test_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_expenses.db"

    monkeypatch.setattr(
        storage,
        "DATABASE_FILE",
        test_database
    )

    storage.initialize_database()

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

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
