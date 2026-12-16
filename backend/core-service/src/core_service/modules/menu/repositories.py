import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from core_service.modules.menu.models import Category, MenuItem
from core_service.modules.restaurant.models import Restaurant


class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, category: Category) -> Category:
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def list_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
        active_only: bool = False,
    ) -> list[Category]:
        query = select(Category).where(Category.restaurant_id == restaurant_id)

        if active_only:
            query = query.where(Category.is_active.is_(True))

        query = query.order_by(
            Category.display_order,
            Category.name,
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        category_id: uuid.UUID,
    ) -> Category | None:
        result = await self.db.execute(
            select(Category).where(
                Category.restaurant_id == restaurant_id,
                Category.id == category_id,
            )
        )
        return result.scalar_one_or_none()

    async def exists_by_name(
        self,
        restaurant_id: uuid.UUID,
        name: str,
        exclude_id: uuid.UUID | None = None,
    ) -> bool:
        query = select(
            select(Category.id)
            .where(
                Category.restaurant_id == restaurant_id,
                func.lower(Category.name) == name.lower(),
                Category.is_active.is_(True),
                *([Category.id != exclude_id] if exclude_id else []),
            )
            .exists()
        )

        result = await self.db.execute(query)
        return bool(result.scalar())

    async def update(self, category: Category) -> Category:
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def delete(self, category: Category) -> None:
        category.is_active = False
        await self.db.flush()

    async def has_active_items(
        self,
        restaurant_id: uuid.UUID,
        category_id: uuid.UUID,
    ) -> bool:
        result = await self.db.execute(
            select(
                select(MenuItem.id)
                .where(
                    MenuItem.restaurant_id == restaurant_id,
                    MenuItem.category_id == category_id,
                    MenuItem.is_active.is_(True),
                )
                .exists()
            )
        )
        return bool(result.scalar())


class MenuItemRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, item: MenuItem) -> MenuItem:
        self.db.add(item)
        await self.db.flush()
        await self.db.refresh(item)
        return item

    async def list_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 50,
        category_id: uuid.UUID | None = None,
        available_only: bool = False,
    ) -> list[MenuItem]:
        query = select(MenuItem).where(
            MenuItem.restaurant_id == restaurant_id,
            MenuItem.is_active.is_(True),
        )

        if category_id:
            query = query.where(MenuItem.category_id == category_id)

        if available_only:
            query = query.where(MenuItem.is_available.is_(True))

        query = query.order_by(MenuItem.name).offset(skip).limit(limit)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        item_id: uuid.UUID,
    ) -> MenuItem | None:
        result = await self.db.execute(
            select(MenuItem).where(
                MenuItem.restaurant_id == restaurant_id,
                MenuItem.id == item_id,
            )
        )
        return result.scalar_one_or_none()

    async def update(self, item: MenuItem) -> MenuItem:
        await self.db.flush()
        await self.db.refresh(item)
        return item

    async def delete(self, item: MenuItem) -> None:
        item.is_active = False
        item.is_available = False
        await self.db.flush()

    async def update_availability(
        self,
        item: MenuItem,
        is_available: bool,
    ) -> MenuItem:
        item.is_available = is_available
        await self.db.flush()
        await self.db.refresh(item)
        return item


class PublicMenuRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_restaurant_by_slug(
        self,
        slug: str,
    ) -> Restaurant | None:
        result = await self.db.execute(
            select(Restaurant).where(
                Restaurant.slug == slug,
                Restaurant.status == "active",
            )
        )
        return result.scalar_one_or_none()

    async def get_public_categories(
        self,
        restaurant_id: uuid.UUID,
    ) -> list[Category]:
        result = await self.db.execute(
            select(Category)
            .where(
                Category.restaurant_id == restaurant_id,
                Category.is_active.is_(True),
            )
            .order_by(Category.display_order, Category.name)
        )
        return list(result.scalars().all())

    async def get_public_items(
        self,
        restaurant_id: uuid.UUID,
    ) -> list[MenuItem]:
        result = await self.db.execute(
            select(MenuItem)
            .where(
                MenuItem.restaurant_id == restaurant_id,
                MenuItem.is_active.is_(True),
                MenuItem.is_available.is_(True),
            )
            .order_by(MenuItem.name)
        )
        return list(result.scalars().all())
