from src.app.models.enums import PaymentMethodType
from src.app.services.gateways.base import BasePaymentGateway
from src.app.services.gateways.mock_gateway import MockGateway
from src.app.services.gateways.stripe_gateway import StripeGateway
from src.app.services.gateways.simulated import SimulatedRedirectGateway, SimulatedQRCodeGateway, SimulatedAsyncGateway, SimulatedPushGateway

def get_gateway(method: PaymentMethodType) -> BasePaymentGateway:
    if method == PaymentMethodType.STRIPE:
        return StripeGateway()
    elif method == PaymentMethodType.ALIPAY:
        return SimulatedRedirectGateway("Alipay", "https://alipay.mock.com")
    elif method == PaymentMethodType.PIX:
        return SimulatedQRCodeGateway("Pix")
    elif method == PaymentMethodType.SEPA:
        return SimulatedAsyncGateway()
    elif method == PaymentMethodType.MPESA:
        return SimulatedPushGateway()
    elif method == PaymentMethodType.MOCK or method == PaymentMethodType.UPI:
        return MockGateway() 
    else:
        return MockGateway()
