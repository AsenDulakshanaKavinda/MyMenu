from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.database.connection import get_db_session
from core_service.modules.restaurant.handlers import (
    RestaurantHandler,
    RestaurantMemberHandler,
    RestaurantSettingsHandler,
)
from core_service.modules.restaurant.repositories import (
    RestaurantMemberRepository,
    RestaurantRepository,
    RestaurantSettingsRepository,
)


def get_restaurant_handler(
    db: AsyncSession = Depends(get_db_session),
) -> RestaurantHandler:
    restaurant_repo = RestaurantRepository(db)
    member_repo = RestaurantMemberRepository(db)
    settings_repo = RestaurantSettingsRepository(db)

    return RestaurantHandler(
        restaurant_repo=restaurant_repo,
        member_repo=member_repo,
        settings_repo=settings_repo,
    )


def get_restaurant_member_handler(
    db: AsyncSession = Depends(get_db_session),
) -> RestaurantMemberHandler:
    return RestaurantMemberHandler(
        member_repo=RestaurantMemberRepository(db),
        restaurant_repo=RestaurantRepository(db),
    )


def get_restaurant_settings_handler(
    db: AsyncSession = Depends(get_db_session),
) -> RestaurantSettingsHandler:
    return RestaurantSettingsHandler(
        settings_repo=RestaurantSettingsRepository(db),
        restaurant_repo=RestaurantRepository(db),
        member_repo=RestaurantMemberRepository(db),
    )
