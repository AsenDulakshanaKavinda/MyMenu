from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession


class OderRepostitory:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db


    async def get_order_details(self, id: str):
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while getting order details: {e!s}"
            ) from e

    async def update_order(self, id: str):
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while updateing order: {e!s}"
            ) from e
