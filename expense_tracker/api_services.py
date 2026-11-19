
from expense_tracker.storage import load_expenses, save_expenses

def create_expense_service(expense_data):
    # 1. Load existing expenses
    expenses = load_expenses()

    # 2. Generate the next ID
    next_id = max((expense["id"] for expense in expenses), default=0) + 1

    # 3. Create the new expense dictionary
    new_expense = {
        "id": next_id,
        "description": expense_data.description,
        "category": expense_data.category,
        "amount": expense_data.amount
    }

    # 4. Append it to the list
    expenses.append(new_expense)

    # 5. Save the list
    save_expenses(expenses)

    # 6. Return the new expense
    return new_expense

def get_all_expenses_service():
    expenses = load_expenses()
    return expenses

def get_expense_service(expense_id):
    # 1. Load expenses
    expenses = load_expenses()
    # 2. Search for the matching ID
    for expense in expenses:
        if expense["id"] == expense_id:
        # 3. Return the matching expense
            return expense
        # 4. Handle the case where it doesn't exist
    return None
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
    return None