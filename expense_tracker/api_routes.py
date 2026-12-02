from fastapi import APIRouter, HTTPException,Query
from expense_tracker.api_schemas import ExpenseCreate, ExpenseListResponse, ExpenseResponse, ExpenseUpdate, DeleteResponse
from expense_tracker.api_services import (
    create_expense_service,
    get_all_expenses_service,
    get_expense_service,
    update_expense_service,
    patch_expense_service,
    delete_expense_service,
)

router = APIRouter()

@router.post(
    "/expenses",
    status_code=201,
    response_model=ExpenseResponse
)
def create_expense(expense_data: ExpenseCreate):
    return create_expense_service(expense_data)
    

# 3. Register the GET endpoint using a decorator
@router.get("/")
# 4. Define home() and return the JSON message
def home():
    return {"message": "Welcome to my Expense Tracker API!"}

# 5. Define health() and return the JSON message
@router.get("/health")

def health():
    return {"status": "healthy"}

# 6. Define get_expense() and return the JSON message
@router.get("/expenses", response_model=ExpenseListResponse)
def get_all_expenses(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    return get_all_expenses_service(
        limit=limit,
        offset=offset
    )

@router.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int):
    expense = get_expense_service(expense_id)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )
    return expense
@router.put(
    "/expenses/{expense_id}",
    response_model=ExpenseResponse
)
def update_expense(expense_id: int, expense_update: ExpenseCreate):
    updated_expense = update_expense_service(
        expense_id,
        expense_update
    )

    if updated_expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return updated_expense

@router.patch(
    "/expenses/{expense_id}",
    response_model=ExpenseResponse
)
def patch_expense(expense_id: int, expense_update: ExpenseUpdate):
    updated_expense = patch_expense_service(
        expense_id,
        expense_update
    )

    if updated_expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return updated_expense
@router.delete("/expenses/{expense_id}", response_model=DeleteResponse)
def delete_expense(expense_id: int):
    result = delete_expense_service(expense_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return result