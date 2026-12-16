from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.common.config import get_settings
from core_service.database.connection import get_db_session
from core_service.modules.orders.handlers import OrderHandler

settings = get_settings()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a request-scoped AsyncSession with commit/rollback handled by get_db_session."""
    async with get_db_session(settings.settings.database_url_async) as session:
        yield session


DbSession = Annotated[AsyncSession, Depends(get_db)]


async def get_order_handler(db: DbSession) -> OrderHandler:
    """Provide a request-scoped OrderHandler wired to the active AsyncSession."""
    return OrderHandler(db)


OrderHandlerDep = Annotated[OrderHandler, Depends(get_order_handler)]
