# Unified Payment Service - Implementation Plan

## Goal
Build a production-ready, security-first Unified Payment Service that orchestrates payments across multiple providers (Stripe, UPI) without storing sensitive data. The system will use a Microservices-ready structure (Modular Monolith for initial simplicity, easily splitable) using Python FastAPI.

## Technology Stack
- **Language**: Python 3.11
- **Framework**: FastAPI
- **Database**: PostgreSQL (Async SQLAlchemy + Alembic for migrations)
- **Settings**: Pydantic Settings
- **Testing**: Pytest + Testcontainers
- **Linting**: Ruff

## Phased Implementation Strategy

### Phase 1: Foundation & Infrastructure
**Goal**: Establish the project skeleton, developer environment, and core utilities.
1.  **Project Structure**: Set up a `src/` layout with clear separation of concerns domain-wise (`auth`, `payment`, `audit`, `common`).
2.  **Environment**: `docker-compose` to spin up PostgreSQL and Redis (for idempotency).
3.  **Core Types**: Define the standard API Response envelope and global exception handlers.
4.  **Configuration**: Centralized `config.py` using `pydantic-settings` to manage secrets and env vars securely.

### Phase 2: Authentication & Seller Onboarding
**Goal**: Allow sellers to register and obtain secure API credentials.
1.  **Models**: `Seller` and `ApiKey` tables. `ApiKey` will store a secured hash, not the raw key.
2.  **Crypto**: Implement API Key generation (using `secrets` module) and hashing (using `passlib` or `bcrypt`).
3.  **API**:
    - `POST /sellers`: Onboard new merchant.
    - `POST /sellers/keys`: Rotate/Create keys.
4.  **Security**: Create a Dependency `get_current_seller` that validates the `X-API-KEY` header.

### Phase 3: Payment Orchestration (Core)
**Goal**: The heart of the system. Handle payment lifecycle statelessly and reliably.
1.  **Idempotency**: Implement a middleware/dependency that checks an `Idempotency-Key` header against Redis to prevent double-charging.
2.  **Data Models**: `Payment` table with a robust State Machine (`PENDING`, `PROCESSING`, `SUCCESS`, `FAILED`, `REFUNDED`).
3.  **Gateway Interface**: Define an abstract `PaymentGateway` class.
    - `initiate_payment(...)`
    - `check_status(...)`
    - `refund(...)`
4.  **Stripe/UPI Adapters**: Implement the interface for Stripe (using `stripe` lib) and a Generic UPI mock.
5.  **API**: `POST /payments` exposed to authenticated sellers.

### Phase 4: Audit & Compliance (The "Log Everything" Layer)
**Goal**: Ensure every action is traceable without saving PCI data.
1.  **Audit Log Model**: `AuditEntry` table containing `trace_id`, `actor`, `action`, `timestamp`, `metadata` (sanitized).
2.  **Async Worker**: Use FastAPI `BackgroundTasks` (or a simple internal queue) to offload audit logging so it doesn't block the main generic request loop.
3.  **Sanitization Service**: A utility that recursively strips `pan`, `cvv`, `account_number` from any dictionary logs before writing to DB.

### Phase 5: Verification & Integration
**Goal**: Prove it works.
1.  **Integration Tests**: Spin up the full app and run a payment flow from start to finish.
2.  **Security Scan**: Basic check to ensure no secrets are logged.

## User Review Required
> [!NOTE]
> I will start with a **Modular Monolith** approach (all services in one FastAPI app but cleanly separated modules). This is faster to build and debug than full distributed microservices for a V1, but allows easy extraction later.

## Verification Plan
### Automated Tests
- Run `pytest` for unit tests of logic.
- Run integration tests with a real Postgres container.
### Manual
- Use HTTP Client (`curl` or `.http` files) to hit the local API:
    1. Register Seller -> Get Key.
    2. Initiate Payment -> Get Redirect URL.
    3. Simulate Webhook -> Payment Success.
    4. Check Logs -> Verify Audit Trail.
