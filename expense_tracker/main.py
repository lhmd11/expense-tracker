
from expense_tracker.expenses import record_expense
from expense_tracker.storage import load_expenses, save_expenses
from expense_tracker.reports import display_summary


def main():
    print("Welcome to the Expense Tracker!")

    expenses = load_expenses()  
    while True:
        print("\n========== EXPENSE TRACKER ==========")
        print("1. Add a new expense")
        print("2. View expense summary")
        print("3. Exit")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            next_id = max( (expense["id"] for expense in expenses), default=0) + 1
            expense = record_expense(next_id)

            if expense is not None:
                expenses.append(expense)
                save_expenses(expenses)
                print("Expense saved successfully!")

        elif choice == "2":
            display_summary(expenses)     

        elif choice == "3":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please select 1, 2, or 3.")



if __name__ == "__main__":
    main()
