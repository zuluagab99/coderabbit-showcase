"""Webhook receiver.

DEMO NOTE: passes raw request bytes to an insecure deserializer. Do NOT ship.
"""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.integrations.webhook_client import handle_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/incoming")
async def incoming(request: Request):
    body = await request.body()
    return handle_webhook(body)
