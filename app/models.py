"""Pydantic request/response schemas."""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class OrderStatus(StrEnum):
    pending = "pending"
    paid = "paid"
    failed = "failed"


class OrderCreate(BaseModel):
    customer_email: str = Field(..., examples=["buyer@example.com"])
    amount: Decimal = Field(..., gt=0, description="Charge amount in the account currency.")
    currency: str = Field(default="USD", min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def _upper(cls, value: str) -> str:
        """
        Convert a currency value to uppercase.
        """
        return value.upper()


class Order(BaseModel):
    id: str
    customer_email: str
    amount: Decimal
    currency: str
    status: OrderStatus


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
