import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.restaurant.models import (
    Restaurant,
    RestaurantMember,
    RestaurantSettings,
)


class RestaurantRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, restaurant: Restaurant) -> Restaurant:
        self.db.add(restaurant)
        await self.db.flush()
        await self.db.refresh(restaurant)
        return restaurant

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
    ) -> Restaurant | None:
        stmt = select(Restaurant).where(
            Restaurant.id == restaurant_id,
            Restaurant.status == "active",
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Restaurant | None:
        stmt = select(Restaurant).where(Restaurant.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def exists_by_slug(self, slug: str) -> bool:
        stmt = select(Restaurant.id).where(Restaurant.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def list_by_user(
        self,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Restaurant]:
        stmt = (
            select(Restaurant)
            .join(
                RestaurantMember,
                RestaurantMember.restaurant_id == Restaurant.id,
            )
            .where(
                RestaurantMember.user_id == user_id,
                RestaurantMember.status == "active",
                Restaurant.status == "active",
            )
            .order_by(Restaurant.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, restaurant: Restaurant) -> Restaurant:
        await self.db.flush()
        await self.db.refresh(restaurant)
        return restaurant

    async def delete(self, restaurant: Restaurant) -> None:
        restaurant.status = "inactive"
        await self.db.flush()


class RestaurantMemberRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        member: RestaurantMember,
    ) -> RestaurantMember:
        self.db.add(member)
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        member_id: uuid.UUID,
    ) -> RestaurantMember | None:
        stmt = select(RestaurantMember).where(
            RestaurantMember.id == member_id,
            RestaurantMember.restaurant_id == restaurant_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_user(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> RestaurantMember | None:
        stmt = select(RestaurantMember).where(
            RestaurantMember.restaurant_id == restaurant_id,
            RestaurantMember.user_id == user_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_membership(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> RestaurantMember | None:
        stmt = select(RestaurantMember).where(
            RestaurantMember.restaurant_id == restaurant_id,
            RestaurantMember.user_id == user_id,
            RestaurantMember.status == "active",
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[RestaurantMember]:
        stmt = (
            select(RestaurantMember)
            .where(
                RestaurantMember.restaurant_id == restaurant_id,
                RestaurantMember.status != "removed",
            )
            .order_by(RestaurantMember.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def exists_by_user(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> bool:
        stmt = select(RestaurantMember.id).where(
            RestaurantMember.restaurant_id == restaurant_id,
            RestaurantMember.user_id == user_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def count_active_owners(
        self,
        restaurant_id: uuid.UUID,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(RestaurantMember)
            .where(
                RestaurantMember.restaurant_id == restaurant_id,
                RestaurantMember.role == "owner",
                RestaurantMember.status == "active",
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def update(
        self,
        member: RestaurantMember,
    ) -> RestaurantMember:
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def delete(self, member: RestaurantMember) -> None:
        member.status = "removed"
        await self.db.flush()


class RestaurantSettingsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        settings: RestaurantSettings,
    ) -> RestaurantSettings:
        self.db.add(settings)
        await self.db.flush()
        await self.db.refresh(settings)
        return settings

    async def get_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
    ) -> RestaurantSettings | None:
        stmt = select(RestaurantSettings).where(
            RestaurantSettings.restaurant_id == restaurant_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update(
        self,
        settings: RestaurantSettings,
    ) -> RestaurantSettings:
        await self.db.flush()
        await self.db.refresh(settings)
        return settings
