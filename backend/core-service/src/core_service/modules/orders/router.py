from fastapi import APIRouter

order_router = APIRouter()

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from core_service.modules.orders.handlers import OrderHandler
from core_service.modules.orders.order_dependencies import get_order_handler
from core_service.modules.orders.schemas import (
    CancelOrderRequest,
    CompleteOrderRequest,
    MakeReadyRequest,
    RejectOrderRequest,
    StartCookingRequest,
)

order_router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@order_router.get(
    "/{restaurant_id}",
    status_code=status.HTTP_200_OK,
)
async def list_orders(
    restaurant_id: UUID,
    order_handler: OrderHandler = Depends(get_order_handler),
    order_status: str | None = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return await order_handler.list_orders(
        restaurant_id=restaurant_id,
        status_filter=order_status,
        skip=skip,
        limit=limit,
    )


@order_router.get(
    "/{order_id}",
    status_code=status.HTTP_200_OK,
)
async def get_order_details(
    order_id: UUID,
    restaurant_id: UUID,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.get_order_details(
        restaurant_id=restaurant_id,
        order_id=order_id,
    )


@order_router.post(
    "/{order_id}/reject",
    status_code=status.HTTP_200_OK,
)
async def reject_order(
    order_id: UUID,
    order: RejectOrderRequest,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.reject_order(
        restaurant_id=order.restaurant_id,
        order_id=order_id,
        staff_id=order.staff_id,
        reason=order.reason,
    )


@order_router.post(
    "/{order_id}/start-preparation",
    status_code=status.HTTP_200_OK,
)
async def start_cooking(
    order_id: UUID,
    order: StartCookingRequest,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.start_cooking(
        order_id=order_id,
        restaurant_id=order.restaurant_id,
        staff_id=order.staff_id,
    )


@order_router.post(
    "/{order_id}/mark-ready",
    status_code=status.HTTP_200_OK,
)
async def make_ready(
    order_id: UUID,
    order: MakeReadyRequest,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.make_ready(
        order_id=order_id,
        restaurant_id=order.restaurant_id,
        staff_id=order.staff_id,
    )


@order_router.post(
    "/{order_id}/complete",
    status_code=status.HTTP_200_OK,
)
async def complete_order(
    order_id: UUID,
    order: CompleteOrderRequest,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.complete_order(
        order_id=order_id,
        restaurant_id=order.restaurant_id,
        staff_id=order.staff_id,
    )


@order_router.post(
    "/{order_id}/cancel",
    status_code=status.HTTP_200_OK,
)
async def cancel_order(
    order_id: UUID,
    order: CancelOrderRequest,
    order_handler: OrderHandler = Depends(get_order_handler),
):
    return await order_handler.cancel_order(
        order_id=order_id,
        restaurant_id=order.restaurant_id,
        staff_id=order.staff_id,
        reason=order.reason,
    )


@order_router.get(
    "/kitchen/queue/{restaurant_id}",
    status_code=status.HTTP_200_OK,
)
async def kitchen_queue(
    restaurant_id: UUID,
    order_handler: OrderHandler = Depends(get_order_handler),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
):
    return await order_handler.kitchen_queue(
        restaurant_id=restaurant_id,
        skip=skip,
        limit=limit,
    )
