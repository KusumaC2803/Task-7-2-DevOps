
import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def sign(payload):
    return hmac.new(
        b"student-demo-secret",
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode(),
        hashlib.sha256,
    ).hexdigest()


def event(event_id="evt-1001"):
    return {
        "event_id": event_id,
        "payment_id": "pay-1001",
        "student_id": "student-01",
        "amount": 100,
        "status": "paid",
    }


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_payment_creates_application_and_duplicate_does_not_create_another():
    payload = event("evt-test-unique")
    headers = {"X-Webhook-Signature": sign(payload)}

    first = client.post("/webhooks/payment", json=payload, headers=headers)
    second = client.post("/webhooks/payment", json=payload, headers=headers)

    assert first.status_code == 200
    assert first.json()["idempotent"] is False
    assert second.status_code == 200
    assert second.json()["idempotent"] is True

    rows = client.get("/applications").json()
    matching = [r for r in rows if r["payment_id"] == "pay-1001"]
    assert len(matching) == 1


def test_bad_signature_is_rejected():
    response = client.post(
        "/webhooks/payment",
        json=event("evt-bad-signature"),
        headers={"X-Webhook-Signature": "wrong"},
    )
    assert response.status_code == 401
