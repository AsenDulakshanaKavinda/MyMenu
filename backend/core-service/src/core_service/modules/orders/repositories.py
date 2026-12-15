import uuid

from sqlalchemy import exists, func, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from core_service.modules.orders.models import (
    Order,
    OrderStatusHistory,
)


class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
        status: str | None = None,
    ) -> list[Order]:

        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.restaurant_id == restaurant_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        if status is not None:
            query = query.where(Order.status == status)

        result = await self.db.execute(query)

        return list(result.scalars().all())

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
    ) -> Order | None:

        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(
                Order.id == order_id,
                Order.restaurant_id == restaurant_id,
            )
        )

        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def update_status(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
        status: str,
    ) -> Order | None:

        query = (
            update(Order)
            .where(
                Order.id == order_id,
                Order.restaurant_id == restaurant_id,
            )
            .values(
                status=status,
                updated_at=func.now(),
            )
            .returning(Order.id)
        )

        try:
            result = await self.db.execute(query)
            updated_id = result.scalar_one_or_none()

            if updated_id is None:
                await self.db.rollback()
                return None

            await self.db.commit()

            return await self.get_by_id(
                restaurant_id=restaurant_id,
                order_id=order_id,
            )

        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_kitchen_queue(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Order]:

        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(
                Order.restaurant_id == restaurant_id,
                Order.status.in_(["ACCEPTED", "PREPARING"]),
            )
            .order_by(Order.created_at.asc())
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(query)

        return list(result.scalars().all())

    async def exists_by_id(
        self,
        restaurant_id: uuid.UUID,
        order_id: uuid.UUID,
    ) -> bool:

        query = select(
            exists().where(
                Order.id == order_id,
                Order.restaurant_id == restaurant_id,
            )
        )

        result = await self.db.execute(query)

        return result.scalar_one()


class OrderStatusHistoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        history: OrderStatusHistory,
    ) -> OrderStatusHistory:

        try:
            self.db.add(history)
            await self.db.flush()
            await self.db.refresh(history)
            await self.db.commit()

            return history

        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def list_by_order(
        self,
        order_id: uuid.UUID,
    ) -> list[OrderStatusHistory]:

        query = (
            select(OrderStatusHistory)
            .where(
                OrderStatusHistory.order_id == order_id,
            )
            .order_by(OrderStatusHistory.created_at.asc())
        )

        result = await self.db.execute(query)

        return list(result.scalars().all())

    async def get_latest_by_order(
        self,
        order_id: uuid.UUID,
    ) -> OrderStatusHistory | None:

        query = (
            select(OrderStatusHistory)
            .where(
                OrderStatusHistory.order_id == order_id,
            )
            .order_by(OrderStatusHistory.created_at.desc())
            .limit(1)
        )

        result = await self.db.execute(query)

        return result.scalar_one_or_none()
