# Banking System

A Django REST Framework banking API for user authentication, account management,
transaction history, transaction detail lookup, and account-to-account money
transfers. The API uses JWT authentication and OpenAPI documentation through
drf-spectacular.

## Tech Stack

- Django 6
- Django REST Framework
- SimpleJWT
- drf-spectacular for Swagger/OpenAPI documentation
- SQLite for local development

## Main API Areas

- `POST /api/v1/auth/register/` - register a user
- `POST /api/v1/auth/login/` - login and receive JWT tokens
- `POST /api/v1/auth/logout/` - logout by blacklisting refresh token
- `POST /api/v1/accounts/` - create an account
- `GET /api/v1/accounts/{account_id}/` - get account details
- `POST /api/v1/transactions/transfer/` - transfer money between accounts
- `GET /api/v1/transactions/account/{account_id}/history/` - account transaction history
- `GET /api/v1/transactions/{transaction_id}/` - transaction details

Swagger UI is available through the configured drf-spectacular docs route.

## 1. Architecture Decisions and Rationale

The project is organized by domain apps:

- `admin_User` handles registration, login, refresh, and logout.
- `accounts` handles account creation and account lookup.
- `transactions` handles transfers and transaction reads.
- `common` stores shared constants and custom exceptions.

The code separates API, business logic, and database access:

- Views receive HTTP requests, validate serializers, and return responses.
- Serializers define request and response data structures.
- Services contain business rules, especially transfer validation and balance updates.
- Repositories isolate database queries and object creation.

This keeps the transfer flow easier to test and reason about. For example,
`TransferAPIView` does not directly update balances. It validates input and
delegates the actual money movement to `TransferService`.

OpenAPI documentation is kept in app-level `swagger.py` files. This avoids
crowding the views with long schema definitions while still keeping each app's
documentation close to its API code.

## 2. Data Flow for a Transfer Request

The transfer flow starts at:

```text
POST /api/v1/transactions/transfer/
```

Expected request body:

```json
{
  "sender_id": "2b6aeb67-ef1f-4a6b-8f63-c44a3cbf8d11",
  "receiver_id": "1aa4c4d1-4c8b-4e29-a0e6-987a3c0ff901",
  "amount": "100.00",
  "currency": "INR",
  "idempotency_key": "txn-1001"
}
```

Flow:

1. `TransferAPIView.post()` receives the request.
2. `TransferSerializer` validates required fields, UUID values, amount, currency, and idempotency key.
3. `TransferService.transferAmount()` checks whether the `idempotency_key` already exists.
4. The sender account is fetched through `AccountRepository`.
5. The sender is validated for existence and active status.
6. The receiver account is fetched through `AccountRepository`.
7. The receiver is validated for existence and active status.
8. The service checks that sender and receiver are different accounts.
9. The service checks that the amount is greater than zero.
10. The service checks that the sender has enough balance.
11. A transaction record is created with `PENDING` status.
12. Sender balance is debited.
13. Receiver balance is credited.
14. The transaction is marked `COMPLETED` and `completed_at` is set.
15. The API returns the created transaction ID.

Successful response:

```json
{
  "message": "Transfer successful",
  "data": {
    "transaction_id": "transaction-uuid"
  }
}
```

### Transfer Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as TransferAPIView
    participant Serializer as TransferSerializer
    participant Service as TransferService
    participant Accounts as AccountRepository
    participant Transactions as TransactionRepository
    participant DB as Database

    Client->>API: POST /api/v1/transactions/transfer/
    API->>Serializer: Validate request body
    Serializer-->>API: validated_data
    API->>Service: transferAmount(validated_data)
    Service->>Transactions: Check idempotency_key
    Transactions->>DB: Query existing transaction
    DB-->>Transactions: Existing transaction or none
    Service->>Accounts: Fetch sender and receiver
    Accounts->>DB: Query account records
    DB-->>Accounts: Account data
    Service->>Service: Validate accounts, amount, balance
    Service->>Transactions: Create PENDING transaction
    Transactions->>DB: Insert transaction
    Service->>DB: Debit sender and credit receiver
    Service->>DB: Mark transaction COMPLETED
    Service-->>API: transaction_record
    API-->>Client: 201 Transfer successful
```

## 3. Trade-offs and Simplifications

The current version makes these trade-offs:

- SQLite is used for local development. It is easy to run, but not ideal for high-concurrency financial workloads.
- Balance updates are performed directly on account records instead of using a double-entry ledger.
- The transfer service creates a `PENDING` transaction and then marks it `COMPLETED`, but failed transaction persistence is not fully implemented yet.
- Currency is stored on both accounts and transactions, but cross-currency validation or conversion is not implemented.
- Account numbers are generated with a random 8-digit number. A production system should use a stronger collision-safe generation strategy.
- Custom exceptions are mapped to a generic `400 Bad Request` response in the transfer API.
- Celery and Redis are present in dependencies, but asynchronous workflows are not currently used in the transfer path.

These simplifications make the project easier to understand, while still showing
the important banking concerns: validation, idempotency, status tracking, and
clear domain separation.

## 4. Scaling Strategy

For production scaling, the system should evolve in these areas:

- Replace SQLite with PostgreSQL.
 
- Add database indexes on frequently queried fields such as `idempotency_key`, `from_account`, `to_account`, and `created_at`.
- Move non-critical work such as notifications, audit exports, and reconciliation jobs to Celery workers.
- Add pagination for transaction history.
- Add rate limiting for authentication and transfer endpoints.
- Add structured logs and metrics for transfer success, failure, latency, and duplicate requests.
- Split read-heavy transaction history queries from write-heavy transfer operations if traffic grows.
- Use a production cache such as Redis for short-lived derived data, but not as the source of truth for balances.

For larger systems, the balance model should move toward ledger-based accounting:
instead of updating only current balances, every debit and credit should be
stored as immutable ledger entries. Account balances can then be derived from
the ledger or maintained as cached summaries.

## 5. Consistency and Concurrency Handling

The current implementation already includes an idempotency key:

```text
Transaction.idempotency_key unique=True
```

This protects the API from processing the same logical transfer multiple times
when a client retries a request with the same key.

The transfer operation is wrapped in a database transaction using
`@transaction.atomic` on `TransferService.transferAmount()`. This means the
transaction record creation, sender debit, receiver credit, and final transaction
status update are committed as one unit. If an exception is raised before the
method completes, Django rolls back the database changes made inside that
operation.

```python
from django.db import transaction

class TransferService:
    @transaction.atomic
    def transferAmount(self, data):
        # validate, create transaction, debit sender, credit receiver, mark completed
        ...
```

 

Recommended consistency rules:

- Always check idempotency before creating a new transaction.
- Enforce `idempotency_key` uniqueness at the database level.
- Lock the accounts involved in a transfer before checking and updating balances.
- Lock accounts in a stable order, such as sorted account IDs, to reduce deadlock risk.
- Keep transaction state transitions explicit: `PENDING`, `COMPLETED`, `FAILED`.
- Store failed transaction records when money movement fails after transaction creation.
- Use decimal values for money and avoid floating point arithmetic.

## System Diagram

```mermaid
flowchart TD
    Client[Client / Swagger UI] --> API[Django REST Framework API]

    API --> Auth[admin_User App]
    API --> Accounts[accounts App]
    API --> Transactions[transactions App]

    Auth --> JWT[SimpleJWT]
    Accounts --> AccountRepo[AccountRepository]
    Transactions --> TransferService[TransferService]
    Transactions --> TransactionRepo[TransactionRepository]

    TransferService --> AccountRepo
    TransferService --> TransactionRepo

    AccountRepo --> DB[(SQLite Database)]
    TransactionRepo --> DB
    JWT --> API
```

## Running Locally

Create and activate a virtual environment, install dependencies, then run:

```bash
python manage.py migrate
python manage.py runserver
```

Run checks:

```bash
python manage.py check
```

Generate OpenAPI schema:

```bash
python manage.py spectacular --format openapi-json
```

## API Documentation

After starting the development server, open Swagger UI at:

```text
http://127.0.0.1:8000/api/v1/auth/api/docs/
```

The raw OpenAPI schema is available at:

```text
http://127.0.0.1:8000/api/v1/auth/api/schema/
```

Redoc documentation is available at:

```text
http://127.0.0.1:8000/api/v1/auth/api/redoc/
```
