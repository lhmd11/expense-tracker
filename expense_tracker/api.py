# 1. Import FastAPI
from fastapi import FastAPI, HTTPException
from expense_tracker.storage import load_expenses, save_expenses
from pydantic import BaseModel, Field, field_validator

class ExpenseCreate(BaseModel):
    description: str = Field(min_length=1)
    category: str = Field(min_length=1)
    amount: float = Field(gt=0)
    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("Description cannot be empty.")
        return cleaned_value
    @field_validator("category")
    @classmethod
    def validate_category(cls, value):
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("Category cannot be empty.")
        return cleaned_value

class ExpenseUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    category: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)

    @field_validator("description", "category", mode="before")
    @classmethod
    def validate_text_fields(cls, value):
        if value is None:
            raise ValueError("This field cannot be null.")

        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError("This field cannot be empty.")

        return cleaned_value

    @field_validator("amount", mode="before")
    @classmethod
    def validate_amount(cls, value):
        if value is None:
            raise ValueError("Amount cannot be null.")

        return value
    
# 2. Create the app instance
app = FastAPI()

@app.post("/expenses", status_code=201)
def create_expense(expense_data: ExpenseCreate):
    expenses = load_expenses()

    next_id = max(
        (expense["id"] for expense in expenses),
        default=0
    ) + 1

    new_expense = {
        "id": next_id,
        "description": expense_data.description,
        "category": expense_data.category,
        "amount": expense_data.amount,
    }

    expenses.append(new_expense)
    save_expenses(expenses)

    return new_expense

# 3. Register the GET endpoint using a decorator
@app.get("/")

# 4. Define home() and return the JSON message
def home():
    return {"message": "Welcome to my Expense Tracker API!"}

# 5. Define health() and return the JSON message
@app.get("/health")

def health():
    return {"status": "healthy"}

# 6. Define get_expense() and return the JSON message
@app.get("/expenses")
def get_all_expenses():
    expenses = load_expenses()
    return expenses

@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    expenses = load_expenses()

    for expense in expenses:
        if expense["id"] == expense_id:
            return expense

    raise HTTPException(
        status_code=404,
        detail="Expense not found"
    )
@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense_update: ExpenseCreate):
    # 1. Load the existing expenses from JSON
    expenses = load_expenses()
    
    # 2. Find the expense with the matching ID
    target_expense = None
    for expense in expenses:
        if expense["id"] == expense_id:
            target_expense = expense
            break
            
    # 3. If the ID doesn't exist, return HTTP 404
    if not target_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
        
    # 4. Replace its description, category, and amount with updated data
    target_expense["description"] = expense_update.description
    target_expense["category"] = expense_update.category
    target_expense["amount"] = expense_update.amount
    
    # 5. Save the updated list back to storage
    save_expenses(expenses)
    
    # 6. Return the updated expense object
    return target_expense

@app.patch("/expenses/{expense_id}")
def patch_expense(expense_id: int, expense_update: ExpenseUpdate):
    # 1. Load the existing expenses from JSON
    expenses = load_expenses()
    
    # 2. Find the expense with the matching ID
    target_expense = None
    for expense in expenses:
        if expense["id"] == expense_id:
            target_expense = expense
            break
            
    # 3. If the ID doesn't exist, return HTTP 404
    if not target_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
        
    # 4. Extract supplied fields using model_dump(exclude_unset=True)
    update_data = expense_update.model_dump(exclude_unset=True)
    
    # 5. Update only the fields that were supplied
    target_expense.update(update_data)
    
    # 6. Save the updated list back to storage
    save_expenses(expenses)
    
    # 7. Return the updated expense object
    return target_expense

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    # 1. Load all expenses from JSON
    expenses = load_expenses()
    
    # 2. Find the expense with the matching ID
    target_expense = None
    for expense in expenses:
        if expense["id"] == expense_id:
            target_expense = expense
            break
            
    # 3. If it doesn't exist, return HTTP 404
    if not target_expense:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )
        
    # 4. Remove the expense from the list
    expenses.remove(target_expense)
    
    # 5. Save the updated list
    save_expenses(expenses)
    
    # 6. Return a success response
    return {"message": "Expense deleted successfully"}