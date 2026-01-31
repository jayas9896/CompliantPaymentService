# Unified Payment Service - Design Document

## 1. Idea
To create a **Unified Payment Service** acting as a secure, compliance-focused payment orchestrator. The core philosophy is **"No Sensitive Data Storage"** (PCI-DSS Descoping). The service acts as a pass-through and audit logger for payments, ensuring strict compliance and high security without retaining critical financial data like Credit Card numbers (PAN) or Bank Account details. It abstracts various payment gateways (starting with Indian UPI and Stripe) into a single unified API for Sellers.

## 2. Functional Requirements
1.  **Payment Processing**:
    *   Support multiple payment methods: Indian UPI and Stripe (USA).
    *   Unified API for initiating payments regardless of the underlying provider.
    *   Handle payment callbacks/webhooks from providers.
2.  **Seller Management**:
    *   Seller Registration and Account Creation.
    *   API Key management for Sellers to integrate their systems.
3.  **Idempotency & Reliability**:
    *   Prevent duplicate payments using idempotency keys.
    *   Reliable state management for transactions (Pending -> Success/Failed).
4.  **Audit & Compliance**:
    *   Immutable audit logs for every transaction step.
    *   Zero retention of sensitive PII/PCI data in persistent storage.

## 3. Non-Functional Requirements
1.  **Security**:
    *   Encryption in Transit (TLS 1.3).
    *   Encryption at Rest (for non-sensitive metadata) using KMS.
    *   Strict API Authentication (OAuth2 / API Keys).
2.  **Compliance**:
    *   Designed to be PCI-DSS compliant (by virtue of not storing card data).
    *   GDPR/Data Privacy adherence.
3.  **High Availability & Scalability**:
    *   Horizontally scalable microservices.
    *   Resilient to downstream provider failures (Circuit Breakers).
4.  **Observability**:
    *   Distributed tracing (Correlation IDs).
    *   Comprehensive monitoring and alerting.

## 4. System Architecture

The system follows a **Microservices Architecture**.

```mermaid
graph TD
    User[Customer] -->|Payment Request| AG[API Gateway]
    Seller[Seller System] -->|Integration/Status| AG

    subgraph "Unified Payment Service"
    AG --> Auth[Auth Service]
    AG --> PayCore[Payment Core Service]
    
    PayCore --> Audit[Audit Service]
    PayCore --> Crypto[Crypto/KMS Service]
    PayCore --> Notif[Notification Service]
    
    PayCore -->|Standardized Request| Adapter[Gateway Adapter]
    
    Adapter -->|Provider Specific| STRIPE[Stripe]
    Adapter -->|Provider Specific| UPI[UPI Provider]
    end

    Auth --> DB_Auth[(Auth DB)]
    PayCore --> DB_Pay[(Payment DB)]
    Audit --> DB_Audit[(Audit Log/Ledger)]
```

## 5. Microservices Breakdown
1.  **Auth Service**: Handles Seller authentication, API Key validation, and session management.
2.  **Payment Core Service**: Orchestrates the payment flow, manages transaction state machine, enforces idempotency.
3.  **Gateway Adapter Service**: Abstracts provider-specific logic (Stripe vs UPI) into a common interface.
4.  **Audit Service**: Asynchronously logs all events for compliance. Uses a write-heavy store.
5.  **Crypto/KMS Service**: Manages key encryption keys (KEK) and data encryption keys (DEK). wrapper around AWS KMS or HashiCorp Vault.
6.  **Notification Service**: Sends webhooks to Sellers regarding payment status updates.

## 6. API Specifications (High Level)

### Payment
*   `POST /v1/payments`: Initiate a payment.
    *   *Input*: `amount`, `currency`, `payment_method_id`, `seller_id`, `idempotency_key`, `return_url`.
    *   *Output*: `payment_id`, `status`, `next_action_url` (if redirect needed).
*   `GET /v1/payments/{payment_id}`: Get payment status.

### Seller
*   `POST /v1/sellers`: Register a new seller.
*   `POST /v1/sellers/api-keys`: tailored key generation.

### Webhooks (Incoming)
*   `POST /v1/webhooks/{provider}`: callback URL for Stripe/UPI providers.

## 7. Dependencies & Technology Stack
*   **Language**: Python 3.11+
*   **Web Framework**: FastAPI (Async support, high performance)
*   **Database**: PostgreSQL (Transactional data), TimescaleDB or ElasticSearch (Audit logs).
*   **Message Queue**: RabbitMQ or Kafka (for async Audit logging and Notifications).
*   **Security**:
    *   `cryptography` library for local encryption ops.
    *   Integration with AWS KMS / HashiCorp Vault.
*   **External Libs**:
    *   `stripe` (Official Stripe SDK)
    *   `httpx` (Async HTTP client for UPI calls)
