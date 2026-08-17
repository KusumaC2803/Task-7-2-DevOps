
import statistics
import time
import requests

BASE_URL = "http://localhost:8000"
times = []

for i in range(30):
    payload = {
        "event_id": f"load-{i}",
        "payment_id": f"pay-load-{i}",
        "student_id": f"student-{i}",
        "amount": 100,
        "status": "paid",
    }
    start = time.perf_counter()
    r = requests.post(f"{BASE_URL}/webhooks/payment", json=payload)
    # The request intentionally omits a valid signature and should be rejected quickly.
    elapsed = (time.perf_counter() - start) * 1000
    times.append(elapsed)

print(f"requests={len(times)}")
print(f"avg_ms={statistics.mean(times):.2f}")
print(f"max_ms={max(times):.2f}")
print(f"target_p95_ms=200")
print("Note: this is a small smoke/load check; it measures rejection-path latency.")
