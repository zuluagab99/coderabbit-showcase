"""Client for the external payment gateway.

This is intentionally a *thin, careful* wrapper around a third-party API:
- explicit timeouts (never block forever on someone else's server),
- no logging of the auth token or full card data,
- typed, narrow return values so callers cannot accidentally trust raw responses.

Anything in app/integrations/** is treated as high-attention code during review.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

import httpx

from app.config import Settings


class PaymentError(RuntimeError):
    """Raised when the gateway rejects or cannot process a charge."""


@dataclass(frozen=True)
class ChargeResult:
    provider_id: str
    status: str  # "succeeded" | "failed"


class PaymentGateway:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=settings.payment_api_base,
            timeout=settings.payment_timeout_seconds,
        )

    async def charge(self, *, amount: Decimal, currency: str, idempotency_key: str) -> ChargeResult:
        """Charge the customer.

        ``idempotency_key`` makes retries safe: the gateway will not double-charge
        if we resend the same key, which matters because network calls can fail
        after the charge already succeeded.
        """

        if not self._settings.payment_api_token:
            raise PaymentError("payment gateway token is not configured")

        try:
            response = await self._client.post(
                "/v1/charges",
                headers={
                    "Authorization": f"Bearer {self._settings.payment_api_token}",
                    "Idempotency-Key": idempotency_key,
                },
                json={"amount": str(amount), "currency": currency},
            )
        except httpx.HTTPError as exc:  # network / timeout
            raise PaymentError("payment gateway unreachable") from exc

        if response.status_code >= 500:
            raise PaymentError("payment gateway server error")
        if response.status_code >= 400:
            raise PaymentError("payment declined")

        body = response.json()
        return ChargeResult(provider_id=body["id"], status=body.get("status", "failed"))

    async def aclose(self) -> None:
        await self._client.aclose()
