import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

_database_file = Path(
    os.getenv("DATABASE_FILE", "expenses.db")
)

DATABASE_FILE = (
    _database_file
    if _database_file.is_absolute()
    else PROJECT_ROOT / _database_file
)
