from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.common.config import get_settings
from core_service.database.connection import get_db_session
from core_service.modules.restaurant.repositories import (
    RestaurantMemberRepository,
)
from core_service.modules.tables.handlers import TableHandler
from core_service.modules.tables.repositories import (
    DiningTableRepository,
    TableQRCodeRepository,
    TableSessionRepository,
)


def get_table_handler(
    db: AsyncSession = Depends(get_db_session),
) -> TableHandler:
    settings = get_settings()

    return TableHandler(
        db=db,
        table_repo=DiningTableRepository(db),
        qr_repo=TableQRCodeRepository(db),
        session_repo=TableSessionRepository(db),
        member_repo=RestaurantMemberRepository(db),
        customer_base_url=settings.customer_base_url,
    )
