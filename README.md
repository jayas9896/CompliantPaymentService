# Unified Payment Service

A secure, compliance-focused payment orchestration service designed to handle high-value transactions across multiple gateways (Stripe, UPI) without storing sensitive PCI data.

## 🚀 Overview

The Unified Payment Service acts as a secure middleware between Sellers and Payment Providers. It is architected to be **PCI-DSS scoped out** by ensuring no sensitive card data (PAN, CVV) is ever persisted in its databases. Instead, it relies on tokenization and strict audit logging.

### Key Features
- **Multi-Gateway Support**: Unified API for Stripe and Indian UPI (Generic/Mock provider).
- **Secure by Design**: Zero-knowledge of sensitive data. API Keys are hashed.
- **Audit Trails**: Immutable, asynchronous audit logs for every transaction step with automatic PII redaction.
- **Idempotency**: Prevents duplicate payments using unique keys.
- **Seller Management**: Self-service onboarding and API Key rotation.
- **Modular Architecture**: Built as a Modular Monolith, ready to be split into Microservices (Auth, Payment, Audit).

## 🛠 Tech Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI (High-performance async web framework)
- **Database**: PostgreSQL 15 (Async SQLAlchemy 2.0)
- **State Store**: Redis 7 (Future use for rate limiting/distributed locks)
- **Validation**: Pydantic v2
- **Testing**: Pytest, Testcontainers

## 📂 Project Structure

```
.
├── src/
│   └── app/
│       ├── api/            # API Routers and Dependencies
│       ├── core/           # Config, Security, Logging
│       ├── db/             # Database connection and Base models
│       ├── models/         # SQLAlchemy Database Models
│       ├── schemas/        # Pydantic Request/Response Models
│       └── services/       # Business Logic & Gateways
├── tests/                  # Unit and Integration Tests
├── docker-compose.yml      # Infrastructure (Postgres, Redis)
├── pyproject.toml          # Dependencies
└── verify_flow.py          # Quick verification script
```

## ⚡ Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.11+

### Installation

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd CompliantPaymentService
   ```

2. **Set up Environment**
   It is recommended to use a virtual environment.
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e .[dev]
   ```

3. **Start Infrastructure**
   Spin up PostgreSQL and Redis using Docker.
   ```bash
   docker-compose up -d
   ```

4. **Run the Application**
   ```bash
   uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   *Note: On first startup, the application will automatically create necessary database tables.*

## 📖 API Documentation

Once the server is running, visit the interactive Swagger UI:
👉 **[http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)**

### Core Endpoints

#### 1. Seller Onboarding
- **Register**: `POST /api/v1/sellers`
  - Input: `{"business_name": "...", "email": "..."}`
- **Get API Key**: `POST /api/v1/sellers/{id}/keys`
  - Returns: `key` (Save this! It is shown only once).

#### 2. Payments
- **Initiate Payment**: `POST /api/v1/payments`
  - Headers: `X-API-KEY: sk_live_...`
  - Input: 
    ```json
    {
      "amount": 1000, 
      "currency": "USD", 
      "payment_method": "STRIPE",
      "idempotency_key": "unique-uuid"
    }
    ```

## 🛡 Security & Compliance

### Authentication
- **API Keys**: Uses `secrets.token_urlsafe` to generate high-entropy keys. Keys are hashed using `bcrypt` before storage.
- **X-API-KEY Authorization**: Custom FastAPI dependency verifies keys per request.

### Audit Logging
- **Service**: `src/app/services/audit_service.py`
- **Mechanism**: Every critical action (Payment Initiated, Success, Failed) is logged.
- **Sanitization**: A recursive scrubber automatically removes keys like `card_number`, `cvv`, `password` from metadata blobs before writing to the DB.

### KMS (Key Management)
- **Current**: Local symmetric encryption using `cryptography` (Fernet).
- **Future**: Drop-in replacement with AWS KMS or HashiCorp Vault.

## 🧪 Testing

Run quality assurance checks:

```bash
# Run tests
pytest
```

## 📝 Configuration

Configuration is managed via `pydantic-settings` in `src/app/core/config.py`.
You can override settings using environment variables or a `.env` file.

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_SERVER` | localhost | Database Host |
| `STRIPE_API_KEY` | None | Stripe Secret Key |
| `SECRET_KEY` | changethis | Internal Secret for Session/JWT |

---
*Built with ❤️ for High Compliance & Security*
