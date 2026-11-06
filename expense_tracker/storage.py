import json
from pathlib import Path

EXPENSES_FILE = Path(__file__).resolve().parent.parent / "expenses.json"


def save_expenses(expenses):
    with open(EXPENSES_FILE, "w") as file:
        json.dump(expenses, file, indent=4)


def load_expenses():
    try:
        with open(EXPENSES_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []