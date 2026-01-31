from fastapi import APIRouter
from src.app.api.endpoints import sellers

api_router = APIRouter()
api_router.include_router(sellers.router, tags=["sellers"])
