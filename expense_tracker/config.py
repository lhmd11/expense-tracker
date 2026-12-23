
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

_database_file = Path(
    os.getenv("DATABASE_FILE", "expenses.db")
)

DATABASE_FILE = (
    _database_file
    if _database_file.is_absolute()
    else PROJECT_ROOT / _database_file
)

if not DATABASE_URL:
    if DATABASE_FILE.is_dir():
        raise ValueError("DATABASE_FILE must point to a file, not a directory")

    if not DATABASE_FILE.parent.exists():
        raise ValueError(
            f"Database directory does not exist: {DATABASE_FILE.parent}"
        )
