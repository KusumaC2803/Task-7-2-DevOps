
import hashlib
import hmac
import json
import os
import requests

BASE_URL = os.getenv("BASE_URL", "http://localhost:8001")
SECRET = os.getenv("WEBHOOK_SECRET", "student-demo-secret")

payload = {
    "event_id": "evt-demo-001",
    "payment_id": "pay-demo-001",
    "student_id": "student-demo",
    "amount": 100,
    "status": "paid",
}

body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
signature = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
headers = {"X-Webhook-Signature": signature}

print("1) First webhook")
print(requests.post(f"{BASE_URL}/webhooks/payment", json=payload, headers=headers).json())

print("\n2) Same webhook again (duplicate)")
print(requests.post(f"{BASE_URL}/webhooks/payment", json=payload, headers=headers).json())

print("\n3) Stored applications")
print(requests.get(f"{BASE_URL}/applications").json())
