from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession
from src.app.db.session import get_db
from src.app.services import auth as auth_service
from src.app import models

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)

async def get_current_seller(
    api_key: str = Security(api_key_header),
    db: AsyncSession = Depends(get_db)
) -> models.Seller:
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Could not validate credentials"
        )
    
    seller = await auth_service.get_seller_by_api_key(db, api_key)
    if not seller:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API Key"
        )
    return seller
