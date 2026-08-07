"""Inbound webhook handling from an external provider.

DEMO NOTE: intentionally insecure third-party integration to exercise the
`security` (deserialization) and `needs-careful-review` rules. Do NOT ship.
"""

from __future__ import annotations

import pickle


def handle_webhook(raw: bytes) -> dict:
    # Insecure deserialization (CWE-502): pickle.loads on attacker-controlled
    # bytes is remote code execution. Also: the payload signature is never
    # verified, so anyone can forge an event.
    event = pickle.loads(raw)
    return {"type": event.get("type"), "id": event.get("id")}
