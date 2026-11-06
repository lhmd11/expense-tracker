from expense_tracker import storage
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
    
    # 2. Temporarily set storage.DATA_FILE to that file using monkeypatch.setattr()
    monkeypatch.setattr(storage, "DATA_FILE", test_file)
    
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
    
    # 2. Set storage.DATA_FILE to that path using monkeypatch
    monkeypatch.setattr(storage, "DATA_FILE", test_file)
    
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