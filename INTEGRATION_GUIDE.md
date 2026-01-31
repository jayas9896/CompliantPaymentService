# Integration Guide: Using Unified Payment Service

This guide explains how to integrate your generic service (Java Spring Boot, Go, Node.js, etc.) with the Unified Payment Service.

## 1. Concept
The Unified Payment Service operates as a REST API. You communicate with it via HTTP.
1.  **Onboard**: Register your service as a "Seller" to get an API Key.
2.  **Request**: You send a POST request to initiate payment.
3.  **Response**: You get an immediate `id` and `status` (PENDING).
4.  **Callback**: Once processing finishes, we call your `webhook_url` with the result.

## 2. Generating Client Libraries
We provide an `openapi.json` spec. You can auto-generate a typed client for your language so you don't have to write HTTP calls manually.

**Example: Generate Java Client**
```bash
# 1. Export spec
python export_openapi.py

# 2. Generate Client (requires Node.js)
npx @openapitools/openapi-generator-cli generate \
   -i openapi.json \
   -g java \
   -o ./my-java-client \
   --additional-properties=library=native
```

## 3. Integration Flow (Java Example)

### Step A: Onboard (One time)
Call `POST /sellers` with your service name and **Webhook URL**.
```json
{
  "business_name": "Ecomm Service",
  "email": "billing@ecomm.internal",
  "webhook_url": "http://ecomm-service:8080/api/payments/callback"
}
```

### Step B: Charge User
In your Java E-comm Checkout logic:

```java
ApiClient defaultClient = Configuration.getDefaultApiClient();
defaultClient.setBasePath("http://payment-service:8000/api/v1");
defaultClient.setApiKey("sk_live_...");

PaymentsApi apiInstance = new PaymentsApi(defaultClient);
PaymentCreate request = new PaymentCreate();
request.setAmount(5000); // $50.00
request.setCurrency("USD");
request.setPaymentMethod(PaymentCreate.PaymentMethodEnum.STRIPE);

try {
    PaymentResponse result = apiInstance.createPayment(request);
    System.out.println("Payment ID: " + result.getId()); 
    // Save ID and set local order status to "PENDING_PAYMENT"
} catch (ApiException e) {
    e.printStackTrace();
}
```

### Step C: Handle Webhook
Expose an endpoint `POST /api/payments/callback` in your service.

**Payload Received:**
```json
{
  "event": "PAYMENT_UPDATE",
  "data": {
    "payment_id": "uuid...",
    "status": "SUCCESS",
    "provider_tx_id": "pi_123..."
  }
}
```

**Java Controller:**
```java
@PostMapping("/api/payments/callback")
public void handleCallback(@RequestBody WebhookPayload payload) {
    if ("SUCCESS".equals(payload.getData().getStatus())) {
        orderService.completeOrder(payload.getData().getPaymentId());
    }
}
```
