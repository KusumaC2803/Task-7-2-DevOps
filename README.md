# Task 7 - Pay-per-Application Flow (DevOps)

## What I built

This task focuses on **webhook idempotency** for a test payment flow.

The demo represents a student paying **₹100**. A payment gateway sends a webhook after payment. The service verifies the webhook signature, stores the event, and creates one application.

If the gateway retries the **same event_id**, the second request is accepted but ignored. This prevents duplicate applications.

## Flow

Payment gateway -> signed webhook -> FastAPI -> SQLite -> application record

## Why event_id is used

Payment gateways can retry webhooks. The `event_id` is the idempotency key. It is stored as a PRIMARY KEY in `webhook_events`, so the same event cannot be processed twice.

## Run locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

## Run with Docker

```bash
docker compose up --build
```

## Demo

With the service running:

```bash
python scripts/demo.py
```

Expected result:
- first webhook: `idempotent: false`
- same webhook again: `idempotent: true`
- `/applications` contains one application for the payment

## Tests

```bash
pytest -q
```

The tests cover health, successful payment + duplicate delivery, and invalid signature handling.

## CI

`.github/workflows/ci.yml` installs the dependencies, runs pytest and compiles the Python files.

## Failure handling

- Invalid signature -> HTTP 401, no application is created.
- Duplicate event -> no second application is created.
- Payment not marked `paid` -> no application is created.
- Payment amount not equal to ₹100 -> no application is created.
- Database state is persisted in `data/payments.db` when using Docker Compose.

## Secrets

`WEBHOOK_SECRET` is read from an environment variable. The demo default is only for local/student testing. A real deployment should use the cloud secret manager and rotate the secret if exposed.

## Staging / production note

For a real service I would replace SQLite with managed PostgreSQL, keep the same environment variables, use a managed secret store, add structured logs/metrics, and deploy through the same CI pipeline to staging before production.

## Rollback

The application is containerized. A bad release can be rolled back by redeploying the previous known-good image. Database changes should be backward-compatible before rollout.

## Evaluation evidence

Suggested live evidence:
1. Show `pytest -q` passing.
2. Start Docker container.
3. Run `python scripts/demo.py`.
4. Show the first webhook creates an application.
5. Send the exact same event again and show `idempotent: true`.
6. Show `/applications` still has one record.
7. Show invalid signature returns 401.
8. Show GitHub Actions CI passed.

## Important limitation

This is a student/test-mode implementation. It does not process real money and should not be connected to a live payment account. The ₹100 flow is simulated with sample payment webhook data.
