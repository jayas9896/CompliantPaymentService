import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Enum as SAEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID

from src.app.db.base_class import Base
from src.app.models.enums import PaymentState, PaymentMethodType

class Payment(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    seller_id = Column(UUID(as_uuid=True), ForeignKey("seller.id"), nullable=False)
    
    amount = Column(Integer, nullable=False) # In cents/smallest unit
    currency = Column(String, default="USD")
    
    payment_method = Column(SAEnum(PaymentMethodType), nullable=False)
    status = Column(SAEnum(PaymentState), default=PaymentState.PENDING, index=True)
    
    provider_transaction_id = Column(String, index=True, nullable=True) # ID from Stripe/UPI
    metadata_blob = Column(JSON, default={}) # Non-sensitive data
    
    idempotency_key = Column(String, index=True, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    seller = relationship("Seller")
