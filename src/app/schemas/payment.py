from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from src.app.models.enums import PaymentState, PaymentMethodType

class PaymentCreate(BaseModel):
    amount: int
    currency: str
    payment_method: PaymentMethodType
    idempotency_key: Optional[str] = None

class PaymentResponse(BaseModel):
    id: UUID
    amount: int
    currency: str
    status: PaymentState
    provider_transaction_id: Optional[str]
    
    class Config:
        from_attributes = True
