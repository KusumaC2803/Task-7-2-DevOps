# Task 7 Runbook

## Objective

Verify that one successful ₹100 payment produces one application even if the payment gateway sends the webhook more than once.

## 1. Start

```bash
docker compose up --build
```

## 2. Health check

```text
GET http://localhost:8000/health
```

Expected:

```json
{"status":"ok"}
```

## 3. Run the end-to-end demo

```bash
python scripts/demo.py
```

Check the two webhook responses:
- first request is processed
- duplicate request is ignored

## 4. Verify persistence

Open:

```text
http://localhost:8000/applications
```

There should be one application for `pay-demo-001`.

## 5. Failure check

Send a webhook with an invalid `X-Webhook-Signature`. Expected response is HTTP 401.

## 6. Test

```bash
pytest -q
```

## 7. Recovery

Stop the container and start it again. With Docker Compose, `./data` is mounted, so the SQLite file remains available.

For production, use PostgreSQL with backups and a tested restore procedure.

## 8. Before hand-off

- [ ] CI is green
- [ ] Duplicate webhook does not create duplicate application
- [ ] Invalid signature is rejected
- [ ] Payment status and amount are checked
- [ ] Secret is not committed to git
- [ ] Demo steps are repeatable
