from expense_tracker import storage
from types import SimpleNamespace

storage.initialize_database()

expense = SimpleNamespace(
    description="Python Course",
    category="Education",
    amount=30.0
)

connection = storage.get_connection()

rows = connection.execute(
    "SELECT * FROM expenses"
).fetchall()

print("Database records:", [dict(row) for row in rows])

connection.close()


expenses = storage.get_all_expenses()
print("All expenses:", expenses)

expense = storage.get_expense(2)
print("Expense with ID 2:", expense)

missing_expense = storage.get_expense(999)
print("Missing expense:", missing_expense)

from types import SimpleNamespace

updated_data = SimpleNamespace(
    description="Advanced Python",
    category="Programming",
    amount=45.0
)

result = storage.patch_expense(2, {"amount": 60.0})
print("Updated expense:", result)

missing = storage.patch_expense(999, {"amount": 60.0})
print("Missing expense update:", missing)

result = storage.delete_expense(2)
print("Expense deleted:", result)

missing = storage.delete_expense(999)
print("Missing expense deleted:", missing)

print("Remaining expenses:", storage.get_all_expenses())

