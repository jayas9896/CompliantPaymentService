from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from datetime import datetime

class ApiKeyBase(BaseModel):
    name: Optional[str] = "Default Key"

class ApiKeyCreate(ApiKeyBase):
    pass

class ApiKeyResponse(ApiKeyBase):
    id: UUID
    key_prefix: str
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class ApiKeyCreated(ApiKeyResponse):
    key: str # The raw key, returned ONLY once upon creation

class SellerBase(BaseModel):
    business_name: str
    email: EmailStr
    webhook_url: Optional[str] = None
    country: str = "US"
    settlement_currency: str = "USD"

class SellerCreate(SellerBase):
    pass

class SellerResponse(SellerBase):
    id: UUID
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
