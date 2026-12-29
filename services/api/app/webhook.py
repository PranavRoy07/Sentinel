from __future__ import annotations

import hashlib
import hmac
from datetime import datetime, timezone
from typing import Any

from app.config import GITHUB_WEBHOOK_SECRET
from app.db import get_connection


def verify_github_signature(raw_body: bytes, signature_header: str | None, secret: str = GITHUB_WEBHOOK_SECRET) -> bool:
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header)


def record_webhook_delivery(delivery_id: str, event_type: str, raw_body: bytes) -> tuple[bool, dict[str, Any]]:
    """Returns (is_new, record). Guarantees idempotency on duplicate GitHub deliveries."""
    payload_hash = hashlib.sha256(raw_body).hexdigest()
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT * FROM webhook_deliveries WHERE delivery_id = ?",
            (delivery_id,),
        ).fetchone()
        if existing:
            return False, dict(existing)
        conn.execute(
            "INSERT INTO webhook_deliveries (delivery_id, event_type, status, attempts, payload_hash, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (delivery_id, event_type, "processed", 1, payload_hash, now),
        )
        conn.commit()
        return True, {
            "delivery_id": delivery_id,
            "event_type": event_type,
            "status": "processed",
            "attempts": 1,
            "payload_hash": payload_hash,
            "created_at": now,
        }
    finally:
        conn.close()
