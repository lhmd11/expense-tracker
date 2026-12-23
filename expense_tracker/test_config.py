import importlib

import pytest

from expense_tracker import config


def test_database_path_cannot_be_directory(tmp_path, monkeypatch):
    directory = tmp_path / "database_folder"
    directory.mkdir()

    with monkeypatch.context() as patch:
        patch.setenv("DATABASE_URL", "")
        patch.setenv("DATABASE_FILE", str(directory))

        with pytest.raises(ValueError, match="must point to a file"):
            importlib.reload(config)

    # Restore the normal configuration after the test.
    importlib.reload(config)


def test_database_parent_directory_must_exist(tmp_path, monkeypatch):
    missing_directory = tmp_path / "missing_folder"
    database_file = missing_directory / "expenses.db"

    with monkeypatch.context() as patch:
        patch.setenv("DATABASE_URL", "")
        patch.setenv("DATABASE_FILE", str(database_file))

        with pytest.raises(ValueError, match="Database directory does not exist"):
            importlib.reload(config)

    importlib.reload(config)
