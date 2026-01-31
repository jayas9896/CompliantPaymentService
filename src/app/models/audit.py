import uuid
from datetime import datetime
from sqlalchemy import Column, String, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID

from src.app.db.base_class import Base

class AuditLog(Base):
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    actor_id = Column(String, index=True, nullable=True) # Seller ID or System
    action = Column(String, index=True) # e.g. "PAYMENT_INITIATED"
    
    resource_id = Column(String, index=True, nullable=True) # Payment ID
    metadata_blob = Column(JSON, default={}) 
    
    # We purposefully do not link this via ForeignKeys to ensure Audit log can stand alone
    # even if references are deleted.
