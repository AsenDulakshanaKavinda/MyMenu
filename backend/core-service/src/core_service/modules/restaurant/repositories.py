import uuid

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.restaurant.models import (
    Restaurant,
    RestaurantMember,
    RestaurantSettings,
)


class RestaurantRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        restaurant: Restaurant,
    ) -> Restaurant:
        self.db.add(restaurant)

        # Send INSERT to database without committing transaction.
        await self.db.flush()

        # opulate generated database values
        await self.db.refresh(restaurant)

        return restaurant

    async def find_by_id(
        self,
        restaurant_id: uuid.UUID,
    ) -> Restaurant | None:
        query = select(Restaurant).where(Restaurant.id == restaurant_id)
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def delete(
        self,
        restaurant_id: uuid.UUID,
    ) -> bool:
        query = delete(Restaurant).where(Restaurant.id == restaurant_id)

        result = await self.db.execute(query)
        await self.db.commit()

        return result.scalar_one_or_none() is None


class RestaurantMemberRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_all_by_restaurant_id(
        self,
        restaurant_id: uuid.UUID,
    ) -> list[RestaurantMember] | None:
        query = select(RestaurantMember).where(
            RestaurantMember.restaurant_id == restaurant_id
        )
        result = await self.db.execute(query)

        return list(result.scalars().all())

    async def create(
        self,
        member: RestaurantMember,
    ) -> RestaurantMember:
        await self.db.flush()
        await self.db.refresh(member)

        return member

    async def find_by_id(
        self,
        member_id: uuid.UUID,
        restaurant_id: uuid.UUID,
    ) -> RestaurantMember | None:
        query = select(RestaurantMember).where(
            RestaurantMember.id == member_id,
            RestaurantMember.restaurant_id == restaurant_id,
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def update_role(
        self,
        member_id: uuid.UUID,
        restaurant_id: uuid.UUID,
        role: str,
    ) -> RestaurantMember | None:
        query = (
            update(RestaurantMember)
            .where(
                RestaurantMember.id == member_id,
                RestaurantMember.restaurant_id == restaurant_id,
            )
            .values(role=role)
            .returning(RestaurantMember)
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def delete(
        self,
        member_id: uuid.UUID,
        restaurant_id: uuid.UUID,
    ) -> bool:
        query = delete(RestaurantMember).where(
            RestaurantMember.id == member_id,
            RestaurantMember.restaurant_id == restaurant_id,
        )

        result = await self.db.execute(query)
        await self.db.commit()

        return result.scalar_one_or_none() is None


class RestaurantSettingsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_restaurant_id(
        self,
        restaurant_id: uuid.UUID,
    ) -> RestaurantSettings | None:
        query = select(RestaurantSettings).where(
            RestaurantSettings.restaurant_id == restaurant_id
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def create(
        self,
        settings: RestaurantSettings,
    ) -> RestaurantSettings:
        await self.db.flush()
        await self.db.refresh(settings)

        return settings

    async def update(
        self,
        restaurant_id: uuid.UUID,
        settings_data: dict,
    ) -> RestaurantSettings | None:
        query = (
            update(RestaurantSettings)
            .where(RestaurantSettings.restaurant_id == restaurant_id)
            .values(**settings_data)
            .returning(RestaurantSettings)
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()
