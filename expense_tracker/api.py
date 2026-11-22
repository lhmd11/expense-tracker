from contextlib import asynccontextmanager
from fastapi import FastAPI

from expense_tracker.api_routes import router
from expense_tracker.storage import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(router)