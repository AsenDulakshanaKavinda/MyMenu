
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.database.connection import get_db_session
from core_service.modules.menu.handlers import MenuHandler
from core_service.modules.menu.repositories import (
    CategoryRepository,
    MenuItemRepository,
    PublicMenuRepository,
)
from core_service.modules.restaurant.repositories import (
    RestaurantMemberRepository,
)


def get_menu_handler(
    db: AsyncSession = Depends(get_db_session),
) -> MenuHandler:
    return MenuHandler(
        db=db,
        category_repo=CategoryRepository(db),
        item_repo=MenuItemRepository(db),
        public_menu_repo=PublicMenuRepository(db),
        member_repo=RestaurantMemberRepository(db),
    )
