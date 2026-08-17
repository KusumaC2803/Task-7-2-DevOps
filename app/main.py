
import hashlib
import hmac
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DB_PATH", "payments.db")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "student-demo-secret")

app = FastAPI(title="PlaceMux Pay-per-Application Demo")


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS webhook_events (
            event_id TEXT PRIMARY KEY,
            payment_id TEXT NOT NULL,
            status TEXT NOT NULL,
            amount INTEGER NOT NULL,
            application_id TEXT,
            received_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            application_id TEXT PRIMARY KEY,
            payment_id TEXT UNIQUE NOT NULL,
            student_id TEXT NOT NULL,
            amount INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


class PaymentWebhook(BaseModel):
    event_id: str = Field(min_length=3)
    payment_id: str = Field(min_length=3)
    student_id: str = Field(min_length=1)
    amount: int = Field(gt=0)
    status: str


@app.get("/health")
def health():
    conn = db()
    conn.close()
    return {"status": "ok"}


def verify_signature(payload: bytes, signature: str | None) -> bool:
    if not signature:
        return False
    expected = hmac.new(WEBHOOK_SECRET.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@app.post("/webhooks/payment")
def payment_webhook(event: PaymentWebhook, x_webhook_signature: str | None = Header(default=None)):
    raw = json.dumps(event.model_dump(), separators=(",", ":"), sort_keys=True).encode()
    if not verify_signature(raw, x_webhook_signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    conn = db()
    existing = conn.execute(
        "SELECT * FROM webhook_events WHERE event_id = ?", (event.event_id,)
    ).fetchone()

    if existing:
        conn.close()
        return {
            "message": "duplicate ignored",
            "event_id": event.event_id,
            "application_id": existing["application_id"],
            "idempotent": True,
        }

    now = datetime.now(timezone.utc).isoformat()
    application_id = None

    if event.status == "paid" and event.amount == 100:
        application_id = "app-" + event.payment_id
        conn.execute(
            """INSERT OR IGNORE INTO applications
            (application_id, payment_id, student_id, amount, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (application_id, event.payment_id, event.student_id, event.amount,
             "submitted", now),
        )

    conn.execute(
        """INSERT INTO webhook_events
        (event_id, payment_id, status, amount, application_id, received_at)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (event.event_id, event.payment_id, event.status, event.amount,
         application_id, now),
    )
    conn.commit()
    conn.close()

    return {
        "message": "payment processed",
        "event_id": event.event_id,
        "payment_id": event.payment_id,
        "application_id": application_id,
        "idempotent": False,
    }


@app.get("/applications")
def applications():
    conn = db()
    rows = conn.execute(
        "SELECT application_id, payment_id, student_id, amount, status, created_at "
        "FROM applications ORDER BY created_at"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
