from expense_tracker import storage
from expense_tracker.api_services import get_expense_service
from fastapi.testclient import TestClient
from expense_tracker.api import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_storage_uses_configured_file(tmp_path, monkeypatch):
    # 1. Create a test file inside tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Temporarily set storage.EXPENSES_FILE to that file using monkeypatch.setattr()
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5}]
    storage.save_expenses(sample_expense)
    
    # 4. Load it using storage.load_expenses()
    loaded_data = storage.load_expenses()
    
    # 5. Assert that the loaded data equals the original sample
    assert loaded_data == sample_expense

def test_create_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Send a POST request to /expenses
    response = client.post(
        "/expenses",
        json={
            "description": "Lunch",
            "category": " Food ",
            "amount": 25.50
        }
    )
    
    # 4. Assert responses
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["category"] == "Food"
    assert data["amount"] == 25.50
    
    # 5. Load the temporary JSON file and verify the expense was saved
    saved_expenses = storage.load_expenses()
    assert saved_expenses == [{
    "id": 1,
    "description": "Lunch",
    "category": "Food",
    "amount": 25.5
}]
def test_get_all_expenses(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5},
                      {"id": 2, "description": "Book", "category": "Education", "amount": 15.0}]
    storage.save_expenses(sample_expense)
    
    # 4. Send a GET request to /expenses
    response = client.get("/expenses")
    
    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data == sample_expense
def test_get_single_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5},
                      {"id": 2, "description": "Book", "category": "Education", "amount": 15.0}]
    storage.save_expenses(sample_expense)
    
    # 4. Send a GET request to /expenses/2
    response = client.get("/expenses/2")
    
    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data == sample_expense[1]  # The second expense in the list

def test_get_nonexistent_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Send a GET request to /expenses/999 (a non-existent expense)
    response = client.get("/expenses/999")

    # 4. Assert responses
    assert response.status_code == 404
    # 5. Assert the error message
    assert response.json() == {"detail": "Expense not found"}

def test_get_expense_service_returns_none_when_missing(tmp_path, monkeypatch):
    test_file = tmp_path / "test_expenses.json"
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    storage.save_expenses([])

    assert get_expense_service(999) is None

def test_update_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5}]
    storage.save_expenses(sample_expense)
    
    # 4. Send a PUT request to /expenses/1 to update the expense
    response = client.put(
        "/expenses/1",
        json={
            "description": "Python Course",
            "category": "Education",
            "amount": 30
        }
    )
    
    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["description"] == "Python Course"
    assert data["category"] == "Education"
    assert data["amount"] == 30

    # 6. Load the temporary JSON file and verify the expense was updated
    updated_expenses = storage.load_expenses()
    assert updated_expenses == [{
        "id": 1,
        "description": "Python Course",
        "category": "Education",
        "amount": 30
    }]
def test_update_nonexistent_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Send a PUT request to /expenses/999 (a non-existent expense)
    response = client.put(
        "/expenses/999",
        json={ "description": "Python Course",
        "category": "Education",
        "amount": 30
        }
    )

    # 4. Assert responses
    assert response.status_code == 404
    # 5. Assert the error message
    assert response.json() == {"detail": "Expense not found"}
def test_patch_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"
    
    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)
    
    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5}]
    storage.save_expenses(sample_expense)
    
    # 4. Send a PATCH request to /expenses/1 to update the expense
    response = client.patch(
        "/expenses/1",
        json={
            "amount": 10
        }
    )
    
    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["description"] == "Coffee"  # Description remains unchanged
    assert data["category"] == "Food"  # Category remains unchanged
    assert data["amount"] == 10

    # 6. Load the temporary JSON file and verify the expense was updated
    updated_expenses = storage.load_expenses()
    assert updated_expenses == [{
        "id": 1,
        "description": "Coffee",
        "category": "Food",
        "amount": 10
    }]
def test_patch_nonexistent_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Send a PATCH request to /expenses/999 (a non-existent expense)
    response = client.patch(
        "/expenses/999",
        json={ "amount": 10 }
    )

    # 4. Assert responses
    assert response.status_code == 404
    # 5. Assert the error message
    assert response.json() == {"detail": "Expense not found"}

def test_delete_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Save a sample expense using storage.save_expenses()
    sample_expense = [{"id": 1, "description": "Coffee", "category": "Food", "amount": 4.5}]
    storage.save_expenses(sample_expense)

    # 4. Send a DELETE request to /expenses/1 to delete the expense
    response = client.delete("/expenses/1")

    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data == {"message": "Expense deleted successfully"}

    # 6. Load the temporary JSON file and verify the expense was deleted
    updated_expenses = storage.load_expenses()
    assert updated_expenses == []

def test_delete_nonexistent_expense(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Send a DELETE request to /expenses/999 (a non-existent expense)
    response = client.delete("/expenses/999")

    # 4. Assert responses
    assert response.status_code == 404
    # 5. Assert the error message
    assert response.json() == {"detail": "Expense not found"}

def test_get_all_expenses_when_empty(tmp_path, monkeypatch):
    # 1. Create a temporary JSON path using tmp_path
    test_file = tmp_path / "test_expenses.json"

    # 2. Set storage.EXPENSES_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "EXPENSES_FILE", test_file)

    # 3. Ensure the file is empty (no expenses)
    storage.save_expenses([])

    # 4. Send a GET request to /expenses
    response = client.get("/expenses")

    # 5. Assert responses
    assert response.status_code == 200
    data = response.json()
    assert data == []  # Should return an empty list