from sqlalchemy.ext.asyncio import AsyncSession
from src.app import models
from src.app.models.enums import PaymentState, PaymentMethodType
from src.app.services.gateways.factory import get_gateway

async def create_payment(
    db: AsyncSession, 
    seller_id: str, 
    amount: int, 
    currency: str, 
    payment_method: PaymentMethodType,
    idempotency_key: str | None = None
) -> models.Payment:
    
    # 1. Create Record (Pending)
    db_payment = models.Payment(
        seller_id=seller_id,
        amount=amount,
        currency=currency,
        payment_method=payment_method,
        status=PaymentState.PENDING,
        idempotency_key=idempotency_key
    )
    db.add(db_payment)
    await db.commit()
    await db.refresh(db_payment)
    
    await audit_service.log_event(
        db, 
        action="PAYMENT_INITIATED", 
        actor_id=seller_id, 
        resource_id=str(db_payment.id),
        metadata={"amount": amount, "currency": currency, "method": payment_method}
    )
    
    # 2. Call Gateway
    gateway = get_gateway(payment_method)
    
    # Metadata for gateway (non-sensitive)
    metadata = {"payment_id": str(db_payment.id), "seller_id": str(seller_id)}
    
    result = await gateway.process_payment(amount, currency, metadata)
    
    # 3. Update Record
    db_payment.status = result.state
    db_payment.provider_transaction_id = result.transaction_id
    db_payment.metadata_blob = str(result.raw_response) # Store as string or valid JSON
    
    if not result.success:
         # Log error details if allowed
         await audit_service.log_event(
            db, 
            action="PAYMENT_FAILED", 
            resource_id=str(db_payment.id),
            metadata={"error": result.error_message}
         )
    else:
         await audit_service.log_event(
            db, 
            action="PAYMENT_SUCCESS", 
            resource_id=str(db_payment.id),
            metadata={"provider_id": result.transaction_id}
         )

    await db.commit()
    await db.refresh(db_payment)
    
    return db_payment
