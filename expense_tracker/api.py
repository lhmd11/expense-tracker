from expense_tracker.logging_config import configure_logging

configure_logging()

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from expense_tracker.api_routes import router
from expense_tracker.storage import initialize_database
from expense_tracker.exceptions import ExpenseNotFoundError


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(ExpenseNotFoundError)
async def expense_not_found_handler(request: Request, exc: ExpenseNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


app.include_router(router)