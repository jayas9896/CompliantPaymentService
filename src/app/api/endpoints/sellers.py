from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.app import schemas, models
from src.app.db.session import get_db
from src.app.services import auth as auth_service

router = APIRouter()

@router.post("/sellers", response_model=schemas.SellerResponse)
async def register_seller(
    seller_in: schemas.SellerCreate,
    db: AsyncSession = Depends(get_db)
):
    # Check if email exists
    # ... logic omitted for brevity, assuming service handles unique constraint exception or we check here
    return await auth_service.create_seller(db, seller_in)

@router.post("/sellers/{seller_id}/keys", response_model=schemas.ApiKeyCreated)
async def create_key(
    seller_id: str,
    db: AsyncSession = Depends(get_db)
):
    # In real app, verify current user owns this seller_id
    key = await auth_service.create_api_key(db, seller_id)
    return key
