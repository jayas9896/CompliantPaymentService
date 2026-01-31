import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID

from src.app.db.base_class import Base

class Seller(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_name = Column(String, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    webhook_url = Column(String, nullable=True) # Callback URL for events
    
    country = Column(String, default="US", nullable=False) # ISO 3166-1 alpha-2
    settlement_currency = Column(String, default="USD", nullable=False) # ISO 4217
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    api_keys = relationship("ApiKey", back_populates="seller", cascade="all, delete-orphan")

class ApiKey(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    seller_id = Column(UUID(as_uuid=True), ForeignKey("seller.id"), nullable=False)
    
    key_prefix = Column(String, nullable=False) # e.g. "pk_live_..." first 8 chars
    hashed_key = Column(String, nullable=False) # stored hash
    
    name = Column(String, default="Default Key")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    seller = relationship("Seller", back_populates="api_keys")
