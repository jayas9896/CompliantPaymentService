from enum import Enum, unique

@unique
class PaymentState(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    REQUIRES_ACTION = "REQUIRES_ACTION" # e.g. 3DS or Redirect
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"

@unique
class PaymentMethodType(str, Enum):
    STRIPE = "STRIPE"
    UPI = "UPI"
    ALIPAY = "ALIPAY"
    SEPA = "SEPA"
    PIX = "PIX"
    MPESA = "MPESA"
    MOCK = "MOCK" # For testing
