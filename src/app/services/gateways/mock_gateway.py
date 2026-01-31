import uuid
from typing import Dict, Any
from src.app.services.gateways.base import BasePaymentGateway, PaymentResult
from src.app.models.enums import PaymentState

class MockGateway(BasePaymentGateway):
    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        # Simulate success
        tx_id = f"mock_{uuid.uuid4()}"
        return PaymentResult(
            success=True,
            state=PaymentState.SUCCESS,
            transaction_id=tx_id,
            raw_response={"message": "Mock payment successful"}
        )

    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
        return PaymentResult(
            success=True,
            state=PaymentState.SUCCESS,
            transaction_id=transaction_id
        )
