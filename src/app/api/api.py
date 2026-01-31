from fastapi import APIRouter
from src.app.api.endpoints import sellers, payments

api_router = APIRouter()
api_router.include_router(sellers.router, tags=["sellers"])
api_router.include_router(payments.router, tags=["payments"])
