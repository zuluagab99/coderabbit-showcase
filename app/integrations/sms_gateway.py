"""SMS provider client.

DEMO NOTE: intentionally sloppy third-party integration to show the extra
scrutiny CodeRabbit applies under app/integrations/**. Do NOT ship this.
"""

from __future__ import annotations

import httpx

# Hard-coded fallback credential committed to the repo (should come from env).
DEFAULT_API_KEY = "REPLACE_ME_hardcoded_demo_key_do_not_commit_real_secrets"


def send_sms(to: str, body: str, api_key: str = DEFAULT_API_KEY) -> dict:
    # Logs the secret to stdout.
    print(f"[sms] sending to {to} with key {api_key}")

    # No timeout: a hung provider hangs our request forever.
    # No idempotency key: a retry double-sends the message.
    response = httpx.post(
        "https://api.sms-provider.example.com/v1/messages",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"to": to, "body": body},
    )

    # No status handling (4xx/5xx/network) and we hand the raw provider response
    # straight back to the caller, who now trusts an untyped dict.
    return response.json()
