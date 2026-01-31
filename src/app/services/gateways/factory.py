from src.app.models.enums import PaymentMethodType
from src.app.services.gateways.base import BasePaymentGateway
from src.app.services.gateways.mock_gateway import MockGateway
from src.app.services.gateways.stripe_gateway import StripeGateway

def get_gateway(method: PaymentMethodType) -> BasePaymentGateway:
    if method == PaymentMethodType.STRIPE:
        return StripeGateway()
    elif method == PaymentMethodType.MOCK or method == PaymentMethodType.UPI:
        # Using Mock for UPI for now as requested we start simple or use specific provider later.
        # User said "Indian UPI", which usually needs a provider like Razorpay/Cashfree/Stripe.
        # Mapping generic UPI to Mock for MVP unless specific provider details given.
        return MockGateway() 
    else:
        return MockGateway()
