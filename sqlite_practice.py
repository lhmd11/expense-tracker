import sqlite3
connection = sqlite3.connect('practice.db')
print("Database created and Successfully Connected to SQLite")

cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL
    )
""")

connection.commit()

print("Expenses table created!")

cursor.execute("DELETE FROM expenses WHERE id = ?", (2,))
connection.commit()

print("Expense deleted successfully!") 

cursor.execute("SELECT * FROM expenses WHERE id = ?", (2,))
expense = cursor.fetchone()

print(expense)

connection.close()