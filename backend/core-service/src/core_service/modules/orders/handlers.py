import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.orders.models import OrderStatusHistory
from core_service.modules.orders.repositories import (
    OrderRepository,
    OrderStatusHistoryRepository,
)


class OrderHandler:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.order_repository = OrderRepository(db)
        self.history_repository = OrderStatusHistoryRepository(db)

    async def list_orders(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
        status_filter: str | None = None,
    ):
        return await self.order_repository.list_by_restaurant(
            restaurant_id=restaurant_id,
            skip=skip,
            limit=limit,
            status=status_filter,
        )

    async def get_order_details(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
    ):
        order = await self.order_repository.get_by_id(
            restaurant_id=restaurant_id,
            order_id=order_id,
        )

        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        return order

    async def reject_order(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
        reason: str,
    ):
        return await self._change_order_status(
            restaurant_id=restaurant_id,
            order_id=order_id,
            staff_id=staff_id,
            expected_status="pending",
            new_status="rejected",
            reason=reason,
        )

    async def start_cooking(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
    ):
        return await self._change_order_status(
            restaurant_id=restaurant_id,
            order_id=order_id,
            staff_id=staff_id,
            expected_status="accepted",
            new_status="preparing",
        )

    async def make_ready(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
    ):
        return await self._change_order_status(
            restaurant_id=restaurant_id,
            order_id=order_id,
            staff_id=staff_id,
            expected_status="preparing",
            new_status="ready",
        )

    async def complete_order(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
    ):
        return await self._change_order_status(
            restaurant_id=restaurant_id,
            order_id=order_id,
            staff_id=staff_id,
            expected_status="ready",
            new_status="completed",
        )

    async def cancel_order(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
        reason: str,
    ):
        return await self._change_order_status(
            restaurant_id=restaurant_id,
            order_id=order_id,
            staff_id=staff_id,
            new_status="cancelled",
            reason=reason,
        )

    async def kitchen_queue(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 50,
    ):
        return await self.order_repository.get_kitchen_queue(
            restaurant_id=restaurant_id,
            skip=skip,
            limit=limit,
        )

    async def _change_order_status(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        staff_id: uuid.UUID,
        new_status: str,
        expected_status: str | None = None,
        reason: str | None = None,
    ):
        try:
            order = await self.order_repository.get_by_id(
                restaurant_id=restaurant_id,
                order_id=order_id,
            )

            if order is None:
                raise HTTPException(
                    status_code=404,
                    detail="Order not found",
                )

            previous_status = order.status

            if expected_status is not None and previous_status != expected_status:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        f"Cannot change order from {previous_status} to {new_status}"
                    ),
                )

            updated_order = await self.order_repository.update_status(
                restaurant_id=restaurant_id,
                order_id=order_id,
                status=new_status,
            )

            if updated_order is None:
                raise HTTPException(
                    status_code=409,
                    detail="Order status changed concurrently",
                )

            history = OrderStatusHistory(
                order_id=order_id,
                previous_status=previous_status,
                new_status=new_status,
                changed_by=staff_id,
                reason=reason,
            )

            await self.history_repository.create(history)

            await self.db.commit()

            return updated_order

        except Exception:
            await self.db.rollback()
            raise
