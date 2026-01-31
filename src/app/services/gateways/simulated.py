import uuid
from typing import Dict, Any
from src.app.services.gateways.base import BasePaymentGateway, PaymentResult
from src.app.models.enums import PaymentState

class SimulatedRedirectGateway(BasePaymentGateway):
    """Simulates flow like Alipay where user is redirected."""
    def __init__(self, provider_name: str, base_url: str):
        self.provider_name = provider_name
        self.base_url = base_url

    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        tx_id = f"{self.provider_name}_{uuid.uuid4()}"
        return PaymentResult(
            success=True,
            state=PaymentState.REQUIRES_ACTION, # Redirect needed
            transaction_id=tx_id,
            next_action_url=f"{self.base_url}/pay?tx={tx_id}",
            raw_response={"status": "redirect_initiated"}
        )

    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
        # Simulate success
        return PaymentResult(success=True, state=PaymentState.SUCCESS, transaction_id=transaction_id)

class SimulatedQRCodeGateway(BasePaymentGateway):
    """Simulates flow like Pix where QR code is generated."""
    def __init__(self, provider_name: str):
        self.provider_name = provider_name

    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        tx_id = f"{self.provider_name}_{uuid.uuid4()}"
        # Mock QR Payload
        qr_code = f"00020126580014{self.provider_name.lower()}.gov...{amount}"
        
        return PaymentResult(
            success=True,
            state=PaymentState.PENDING, # Waiting for scan
            transaction_id=tx_id,
            raw_response={"qr_code": qr_code, "qr_image": "http://placeholder/qr.png"}
        )

    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
         return PaymentResult(success=True, state=PaymentState.SUCCESS, transaction_id=transaction_id)

class SimulatedAsyncGateway(BasePaymentGateway):
    """Simulates flow like SEPA/ACH which is pending for a long time."""
    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        tx_id = f"sepa_{uuid.uuid4()}"
        return PaymentResult(
            success=True,
            state=PaymentState.PENDING,
            transaction_id=tx_id,
            raw_response={"message": "Debit instruction received"}
        )

    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
         # In reality, this changes days later.
         return PaymentResult(success=True, state=PaymentState.PENDING, transaction_id=transaction_id)

class SimulatedPushGateway(BasePaymentGateway):
    """Simulates flow like M-Pesa (STK Push)."""
    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        tx_id = f"mpesa_{uuid.uuid4()}"
        return PaymentResult(
            success=True,
            state=PaymentState.PENDING, # Waiting for user PIN on mobile
            transaction_id=tx_id,
            raw_response={"message": "STK Push sent to mobile"}
        )
    
    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
         return PaymentResult(success=True, state=PaymentState.SUCCESS, transaction_id=transaction_id)
