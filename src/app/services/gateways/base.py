from abc import ABC, abstractmethod
from typing import Any, Dict
from src.app.models.enums import PaymentState

class PaymentResult:
    def __init__(
        self, 
        success: bool, 
        state: PaymentState, 
        transaction_id: str | None = None,
        raw_response: Dict[str, Any] | None = None,
        next_action_url: str | None = None,
        error_message: str | None = None
    ):
        self.success = success
        self.state = state
        self.transaction_id = transaction_id
        self.raw_response = raw_response or {}
        self.next_action_url = next_action_url
        self.error_message = error_message

class BasePaymentGateway(ABC):
    @abstractmethod
    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        pass
    
    @abstractmethod
    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
        pass
