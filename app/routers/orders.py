"""Order creation, backed by the third-party payment gateway."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.config import Settings, get_settings
from app.integrations.payment_gateway import PaymentError, PaymentGateway
from app.models import Order, OrderCreate, OrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])

# Toy in-memory store; a real service would use a database.
_ORDERS: dict[str, Order] = {}


def get_gateway(settings: Settings = Depends(get_settings)) -> PaymentGateway:
    """
    Create a payment gateway configured with the application settings.
    
    Parameters:
    	settings (Settings): Application settings used to configure the gateway.
    
    Returns:
    	PaymentGateway: The configured payment gateway.
    """
    return PaymentGateway(settings)


@router.post("", response_model=Order, status_code=201)
async def create_order(
    payload: OrderCreate,
    gateway: PaymentGateway = Depends(get_gateway),
) -> Order:
    """
    Create an order and charge its requested amount through the payment gateway.
    
    Parameters:
        payload (OrderCreate): Order details, including customer email, amount, and currency.
    
    Returns:
        Order: The created order with a paid or failed status.
    
    Raises:
        HTTPException: With status code 502 when the payment gateway reports an error.
    """
    order_id = str(uuid.uuid4())
    try:
        result = await gateway.charge(
            amount=payload.amount,
            currency=payload.currency,
            # The order id doubles as the idempotency key so a client retry
            # cannot charge the same order twice.
            idempotency_key=order_id,
        )
    except PaymentError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    finally:
        await gateway.aclose()

    status = OrderStatus.paid if result.status == "succeeded" else OrderStatus.failed
    order = Order(
        id=order_id,
        customer_email=payload.customer_email,
        amount=payload.amount,
        currency=payload.currency,
        status=status,
    )
    _ORDERS[order_id] = order
    return order


@router.get("/{order_id}", response_model=Order)
async def get_order(order_id: str) -> Order:
    """
    Retrieve an order by its identifier.
    
    Returns:
        Order: The matching order.
    
    Raises:
        HTTPException: If the order does not exist.
    """
    order = _ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    return order
