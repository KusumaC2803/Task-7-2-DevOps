# Verification Notes

## Definition of Done

| Requirement | Evidence |
|---|---|
| Webhook processing is idempotent | `event_id` primary key + duplicate test |
| Persisted/real | SQLite tables store webhook and application records |
| End-to-end demo | `scripts/demo.py` |
| Error handling | Signature, status and amount checks |
| CI | GitHub Actions workflow |

## Expected scoring evidence

**Core deliverable (50):** demonstrate first delivery and duplicate delivery live.

**Real-data quality (20):** use the supplied sample payment record and show the persisted application record.

**Live verification (15):** show pytest, Docker run, API response and stored record.

**Failure/edge cases (15):** demonstrate invalid signature and explain failed/non-paid payment handling.

## Demo talking points

"I used the gateway event_id as the idempotency key. The event is persisted before another delivery can create a second application. The second delivery returns successfully but is marked as a duplicate. This is important because payment gateways can retry webhooks."

## What I would improve for production

- Managed PostgreSQL instead of SQLite
- Secret manager and secret rotation
- Structured application logs
- Metrics and alerting
- Gateway-specific signature scheme
- Retry/dead-letter handling
- Staging and production environments
- Automated deployment and rollback
