from typing import Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from src.app import models

# Sensitive keys to scrub
SENSITIVE_KEYS = {"card_number", "cvv", "cvc", "password", "secret", "pan"}

def sanitize(data: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively redact sensitive keys."""
    if not isinstance(data, dict):
        return data
        
    cleaned = {}
    for k, v in data.items():
        if k.lower() in SENSITIVE_KEYS:
            cleaned[k] = "[REDACTED]"
        elif isinstance(v, dict):
            cleaned[k] = sanitize(v)
        elif isinstance(v, list):
            cleaned[k] = [sanitize(i) if isinstance(i, dict) else i for i in v]
        else:
            cleaned[k] = v
    return cleaned

async def log_event(
    db: AsyncSession, 
    action: str, 
    actor_id: str | None = None, 
    resource_id: str | None = None, 
    metadata: Dict[str, Any] = None
):
    safe_metadata = sanitize(metadata) if metadata else {}
    
    audit_entry = models.AuditLog(
        actor_id=actor_id,
        action=action,
        resource_id=resource_id,
        metadata_blob=safe_metadata
    )
    db.add(audit_entry)
    # We commit here because usually audit logs are critical. 
    # In high scale, push to Kafka/Queue instead.
    await db.commit()
