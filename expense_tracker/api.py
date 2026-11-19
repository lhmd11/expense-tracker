from fastapi import FastAPI
from expense_tracker.api_routes import router

app = FastAPI()

app.include_router(router)