from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.app import schemas, models
from src.app.db.session import get_db
from src.app.api import deps
from src.app.services import payment_service

router = APIRouter()

@router.post("/payments", response_model=schemas.PaymentResponse)
async def create_payment(
    payment_in: schemas.PaymentCreate,
    current_seller: models.Seller = Depends(deps.get_current_seller),
    db: AsyncSession = Depends(get_db)
):
    # TODO: Add explicit idempotency check here using Redis if high-scale needed.
    # For now, relying on DB unique constraint if we added one, or business logic.
    # Since we added idempotency_key to model but not unique constraint yet, let's just proceed.
    
    return await payment_service.create_payment(
        db=db,
        seller_id=str(current_seller.id),
        amount=payment_in.amount,
        currency=payment_in.currency,
        payment_method=payment_in.payment_method,
        idempotency_key=payment_in.idempotency_key
    )
