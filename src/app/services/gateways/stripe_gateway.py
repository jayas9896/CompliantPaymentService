from typing import Dict, Any
import stripe
from src.app.core.config import settings
from src.app.services.gateways.base import BasePaymentGateway, PaymentResult
from src.app.models.enums import PaymentState

stripe.api_key = settings.STRIPE_API_KEY

class StripeGateway(BasePaymentGateway):
    async def process_payment(self, amount: int, currency: str, metadata: Dict[str, Any]) -> PaymentResult:
        try:
             # Create a PaymentIntent
            intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata=metadata,
                automatic_payment_methods={"enabled": True},
            )
            
            state = PaymentState.PENDING
            if intent.status == 'succeeded':
                state = PaymentState.SUCCESS
            elif intent.status == 'requires_action':
                state = PaymentState.REQUIRES_ACTION
                
            return PaymentResult(
                success=True,
                state=state,
                transaction_id=intent.id,
                raw_response=intent,
                next_action_url=None # Client secret handles this usually in Stripe SDK
            )
        except stripe.error.StripeError as e:
            return PaymentResult(
                success=False,
                state=PaymentState.FAILED,
                error_message=str(e)
            )

    async def get_payment_status(self, transaction_id: str) -> PaymentResult:
        try:
            intent = stripe.PaymentIntent.retrieve(transaction_id)
            state = PaymentState.PENDING
            if intent.status == 'succeeded':
                state = PaymentState.SUCCESS
            # ... map other statuses
            return PaymentResult(success=True, state=state, transaction_id=transaction_id)
        except Exception as e:
            return PaymentResult(success=False, state=PaymentState.FAILED, error_message=str(e))
