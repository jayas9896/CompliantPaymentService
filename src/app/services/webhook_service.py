import httpx
import asyncio
from typing import Dict, Any
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.app import models

async def dispatch_webhook(webhook_url: str, event_type: str, payload: Dict[str, Any]):
    """
    Sends a POST request to the client's webhook URL.
    This should be run as a BackgroundTask in FastAPI.
    """
    if not webhook_url:
        return

    full_payload = {
        "event": event_type,
        "data": payload
    }
    
    try:
        async with httpx.AsyncClient() as client:
            # Add timeout and retries in a real production system
            await client.post(webhook_url, json=full_payload, timeout=5.0)
    except Exception as e:
        # Log failure (or use a dead letter queue)
        print(f"Webhook delivery failed to {webhook_url}: {e}")

async def notify_payment_completion(
    db: AsyncSession,
    payment_id: str,
    seller_id: str
):
    # Retrieve webhook URL
    result = await db.execute(select(models.Seller.webhook_url).where(models.Seller.id == seller_id))
    webhook_url = result.scalar_one_or_none()
    
    if not webhook_url:
        return
        
    # Retrieve latest payment status
    # Note: re-querying to get fresh state if needed, or pass in payment obj
    # Here assuming we just want to send what we have. 
    # For better consistency, passing the object is better but let's re-fetch to be safe.
    stmt = select(models.Payment).where(models.Payment.id == payment_id)
    r = await db.execute(stmt)
    payment = r.scalar_one()
    
    payload = {
        "payment_id": str(payment.id),
        "status": payment.status.value,
        "amount": payment.amount,
        "currency": payment.currency,
        "provider_tx_id": payment.provider_transaction_id
    }
    
    await dispatch_webhook(webhook_url, "PAYMENT_UPDATE", payload)
