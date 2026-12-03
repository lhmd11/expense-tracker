from expense_tracker import storage
from expense_tracker.exceptions import ExpenseNotFoundError

def create_expense_service(expense_data):
    return storage.create_expense(expense_data)

def get_all_expenses_service(limit=10, offset=0):
    result = storage.get_all_expenses(limit=limit, offset=offset)

    has_next = offset + len(result["items"]) < result["total"]

    return {
        "items": result["items"],
        "total": result["total"],
        "limit": limit,
        "offset": offset,
        "has_next": has_next
    }

def get_expense_service(expense_id):
    expense = storage.get_expense(expense_id)

    if expense is None:
        raise ExpenseNotFoundError("Expense not found")

    return expense

def update_expense_service(expense_id, expense_data):
    updated = storage.update_expense(expense_id, expense_data)

    if updated is None:
        raise ExpenseNotFoundError("Expense not found")

    return updated

def patch_expense_service(expense_id, expense_update):
    update_data = expense_update.model_dump(exclude_unset=True)

    updated = storage.patch_expense(expense_id, update_data)

    if updated is None:
        raise ExpenseNotFoundError("Expense not found")

    return updated

def delete_expense_service(expense_id):
    deleted = storage.delete_expense(expense_id)

    if not deleted:
        raise ExpenseNotFoundError("Expense not found")

    return {"message": "Expense deleted successfully"}

'''
def update_expense_service(expense_id, expense_data):
    # 1. Load expenses
    expenses = load_expenses()
    # 2. Find the matching expense
    for expense in expenses:
        if expense["id"] == expense_id:
            # 3. Update its fields
            expense["description"] = expense_data.description
            expense["category"] = expense_data.category
            expense["amount"] = expense_data.amount
            # 4. Save the updated list
            save_expenses(expenses)
            # 5. Return the updated expense
            return expense
    # 3. If not found, return None
    return None
def patch_expense_service(expense_id, expense_update):
    # 1. Load expenses
    expenses = load_expenses()
    # 2. Find the matching expense
    for expense in expenses:
        if expense["id"] == expense_id:
            # 3. Update only the fields that were supplied
            for key, value in expense_update.model_dump(exclude_unset=True).items():
                expense[key] = value
            # 4. Save the updated list
            save_expenses(expenses)
            # 5. Return the updated expense
            return expense
    # 6. If not found, return None
    return None
def delete_expense_service(expense_id):
    # 1. Load expenses
    expenses = load_expenses()
    # 2. Find the matching expense
    for expense in expenses:
        if expense["id"] == expense_id:
            # 3. Remove the expense from the list
            expenses.remove(expense)
            # 4. Save the updated list
            save_expenses(expenses)
            # 5. Return a success message
            return {"message": "Expense deleted successfully"}
    # 6. If not found, return None
    return None'''