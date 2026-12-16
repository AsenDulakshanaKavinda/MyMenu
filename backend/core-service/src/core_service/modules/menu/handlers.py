

import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.menu.models import Category, MenuItem
from core_service.modules.menu.repositories import (
    CategoryRepository,
    MenuItemRepository,
    PublicMenuRepository,
)
from core_service.modules.menu.schemas import (
    CategoryCreate,
    CategoryUpdate,
    MenuItemCreate,
    MenuItemUpdate,
)


class MenuHandler:
    def __init__(
        self,
        db: AsyncSession,
        category_repo: CategoryRepository,
        item_repo: MenuItemRepository,
        public_menu_repo: PublicMenuRepository,
        member_repo,
    ):
        self.db = db
        self.category_repo = category_repo
        self.item_repo = item_repo
        self.public_menu_repo = public_menu_repo
        self.member_repo = member_repo

    async def _require_manager(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ):
        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if not membership:
            raise HTTPException(
                status_code=403,
                detail="You are not a member of this restaurant",
            )

        if membership.role not in ("owner", "manager"):
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to manage the menu",
            )

        return membership

    async def _require_staff(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ):
        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if not membership:
            raise HTTPException(
                status_code=403,
                detail="You are not a member of this restaurant",
            )

        return membership

    
    # Categories
    

    async def create_category(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        data: CategoryCreate,
    ):
        await self._require_manager(restaurant_id, user_id)

        if await self.category_repo.exists_by_name(
            restaurant_id,
            data.name,
        ):
            raise HTTPException(
                status_code=409,
                detail="A category with this name already exists",
            )

        category = Category(
            restaurant_id=restaurant_id,
            **data.model_dump(),
        )

        try:
            category = await self.category_repo.create(category)
            await self.db.commit()
            await self.db.refresh(category)
            return category
        except IntegrityError:
            await self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Could not create category because of a database conflict",
            )
        except Exception:
            await self.db.rollback()
            raise

    async def list_categories(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ):
        await self._require_staff(restaurant_id, user_id)

        return await self.category_repo.list_by_restaurant(
            restaurant_id,
            active_only=False,
        )

    async def update_category(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        category_id: uuid.UUID,
        data: CategoryUpdate,
    ):
        await self._require_manager(restaurant_id, user_id)

        category = await self.category_repo.get_by_id(
            restaurant_id,
            category_id,
        )

        if not category or not category.is_active:
            raise HTTPException(
                status_code=404,
                detail="Category not found",
            )

        changes = data.model_dump(exclude_unset=True)

        if "name" in changes and changes["name"] is not None:
            if await self.category_repo.exists_by_name(
                restaurant_id,
                changes["name"],
                exclude_id=category_id,
            ):
                raise HTTPException(
                    status_code=409,
                    detail="A category with this name already exists",
                )

        for field, value in changes.items():
            setattr(category, field, value)

        try:
            await self.category_repo.update(category)
            await self.db.commit()
            await self.db.refresh(category)
            return category
        except IntegrityError:
            await self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Could not update category because of a database conflict",
            )
        except Exception:
            await self.db.rollback()
            raise

    async def delete_category(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        category_id: uuid.UUID,
    ):
        await self._require_manager(restaurant_id, user_id)

        category = await self.category_repo.get_by_id(
            restaurant_id,
            category_id,
        )

        if not category or not category.is_active:
            raise HTTPException(
                status_code=404,
                detail="Category not found",
            )

        if await self.category_repo.has_active_items(
            restaurant_id,
            category_id,
        ):
            raise HTTPException(
                status_code=409,
                detail="Move or deactivate this category's menu items before deleting it",
            )

        try:
            await self.category_repo.delete(category)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    
    # Menu items
    

    async def create_menu_item(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        data: MenuItemCreate,
    ):
        await self._require_manager(restaurant_id, user_id)

        category = await self.category_repo.get_by_id(
            restaurant_id,
            data.category_id,
        )

        if not category or not category.is_active:
            raise HTTPException(
                status_code=404,
                detail="Active category not found",
            )

        values = data.model_dump()

        if values["image_url"] is not None:
            values["image_url"] = str(values["image_url"])

        item = MenuItem(
            restaurant_id=restaurant_id,
            **values,
        )

        try:
            item = await self.item_repo.create(item)
            await self.db.commit()
            await self.db.refresh(item)
            return item
        except IntegrityError:
            await self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Could not create menu item because of a database conflict",
            )
        except Exception:
            await self.db.rollback()
            raise

    async def list_menu_items(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 50,
        category_id: uuid.UUID | None = None,
    ):
        await self._require_staff(restaurant_id, user_id)

        return await self.item_repo.list_by_restaurant(
            restaurant_id=restaurant_id,
            skip=skip,
            limit=limit,
            category_id=category_id,
        )

    async def get_menu_item(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
    ):
        await self._require_staff(restaurant_id, user_id)

        item = await self.item_repo.get_by_id(
            restaurant_id,
            item_id,
        )

        if not item:
            raise HTTPException(
                status_code=404,
                detail="Menu item not found",
            )

        return item

    async def update_menu_item(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
        data: MenuItemUpdate,
    ):
        await self._require_manager(restaurant_id, user_id)

        item = await self.item_repo.get_by_id(
            restaurant_id,
            item_id,
        )

        if not item or not item.is_active:
            raise HTTPException(
                status_code=404,
                detail="Menu item not found",
            )

        changes = data.model_dump(exclude_unset=True)

        if "category_id" in changes:
            category_id = changes["category_id"]

            if category_id is None:
                raise HTTPException(
                    status_code=422,
                    detail="category_id cannot be null",
                )

            category = await self.category_repo.get_by_id(
                restaurant_id,
                category_id,
            )

            if not category or not category.is_active:
                raise HTTPException(
                    status_code=404,
                    detail="Active category not found",
                )

        if "image_url" in changes and changes["image_url"] is not None:
            changes["image_url"] = str(changes["image_url"])

        # Required fields cannot be set to null.
        non_nullable = {
            "name",
            "price",
            "currency",
            "is_vegetarian",
            "spice_level",
            "allergens",
            "is_active",
        }

        for field in non_nullable:
            if field in changes and changes[field] is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{field} cannot be null",
                )

        for field, value in changes.items():
            setattr(item, field, value)

        try:
            await self.item_repo.update(item)
            await self.db.commit()
            await self.db.refresh(item)
            return item
        except IntegrityError:
            await self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Could not update menu item because of a database conflict",
            )
        except Exception:
            await self.db.rollback()
            raise

    async def delete_menu_item(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
    ):
        await self._require_manager(restaurant_id, user_id)

        item = await self.item_repo.get_by_id(
            restaurant_id,
            item_id,
        )

        if not item or not item.is_active:
            raise HTTPException(
                status_code=404,
                detail="Menu item not found",
            )

        try:
            await self.item_repo.delete(item)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def change_availability(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
        is_available: bool,
    ):
        await self._require_manager(restaurant_id, user_id)

        item = await self.item_repo.get_by_id(
            restaurant_id,
            item_id,
        )

        if not item or not item.is_active:
            raise HTTPException(
                status_code=404,
                detail="Menu item not found",
            )

        try:
            await self.item_repo.update_availability(
                item,
                is_available,
            )
            await self.db.commit()
            await self.db.refresh(item)
            return item
        except Exception:
            await self.db.rollback()
            raise

    
    # Public menu
    

    async def get_public_menu(self, slug: str):
        restaurant = await self.public_menu_repo.get_restaurant_by_slug(
            slug
        )

        if not restaurant:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found",
            )

        categories = await self.public_menu_repo.get_public_categories(
            restaurant.id
        )

        items = await self.public_menu_repo.get_public_items(
            restaurant.id
        )

        return {
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "categories": categories,
            "items": items,
        }
