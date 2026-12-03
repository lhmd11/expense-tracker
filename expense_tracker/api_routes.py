from fastapi import APIRouter,Query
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
@router.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int):
    return get_expense_service(expense_id)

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

@router.put(
    "/expenses/{expense_id}",
    response_model=ExpenseResponse
)
def update_expense(expense_id: int, expense_update: ExpenseCreate):
    return update_expense_service(expense_id, expense_update)

@router.patch(
    "/expenses/{expense_id}",
    response_model=ExpenseResponse
)
def patch_expense(expense_id: int, expense_update: ExpenseUpdate):
    return patch_expense_service(expense_id, expense_update)


@router.delete("/expenses/{expense_id}", response_model=DeleteResponse)
def delete_expense(expense_id: int):
    return delete_expense_service(expense_id)