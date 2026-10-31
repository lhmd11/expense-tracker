
from expense_tracker.expenses import calculate_total

def display_summary(expenses):
    print("\n========== EXPENSE SUMMARY ==========")

    for index, saved_expense in enumerate(expenses, start=1):
        print(
            f"{index}. {saved_expense['description']} | "
            f"{saved_expense['category']} | "
            f"{saved_expense['amount']:.2f}"
        )

    print(f"\nNumber of expenses: {len(expenses)}")
    print(f"Total expenses: {calculate_total(expenses):.2f}")
    print("=====================================")