TAX_RATE = 0.10


def calculate_tax(amount):
    if amount < 0:
        raise ValueError("Amount cannot be negative")

    return amount * TAX_RATE


def calculate_total_with_tax(amount):
    tax = calculate_tax(amount)
    return amount + tax


def calculate_total(expenses):
    total = 0

    for expense in expenses:
        total += expense["amount"]

    return total


def record_expense(expense_id):
    while True:
        description = input("What did you spend money on? ").strip().title()

        if not description:
            print("Expense description cannot be empty.")
            continue

        break

    while True:
        category = input("What category is this expense? ").strip().title()

        if not category:
            print("Expense category cannot be empty.")
            continue

        break

    while True:
        try:
            amount = float(input("How much did it cost? "))
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            continue

        if amount <= 0:
            print("Expense amount must be greater than zero.")
            continue

        break

    print(f"Expense amount: {amount:.2f}")

    tax = calculate_tax(amount)
    total = calculate_total_with_tax(amount)

    print(f"Tax (10%): {tax:.2f}")
    print(f"Total with tax: {total:.2f}")

    expense = {
        "id": expense_id,
        "description": description,
        "amount": amount,
        "category": category,
    }

    return expense