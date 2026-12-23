import pytest
from expense_tracker import storage


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_expenses.db"

    monkeypatch.setattr(
        storage,
        "DATABASE_FILE",
        test_database
    )
    monkeypatch.setattr(
    storage,
    "DATABASE_URL",
    None,
    raising=False
    )

    storage.initialize_database()