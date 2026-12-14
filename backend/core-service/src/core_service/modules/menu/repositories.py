from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.menu.schemas import (
    ChangeAvailability,
    CreateCategory,
    CreateMenuItem,
    UpdateCategory,
    UpdateMenuItem,
)


class MenuRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def crete_category(self, payload: CreateCategory):
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while creating categoty: {e!s}"
            ) from e

    async def list_categories(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while getting categoty: {e!s}"
            ) from e

    async def update_categories(self, payload: UpdateCategory) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while updating categoty: {e!s}"
            ) from e

    async def delete_categories(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while deleting categoty: {e!s}"
            ) from e

    async def crete_menu_item(self, payload: CreateMenuItem):
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while creating menu items: {e!s}"
            ) from e

    async def list_menu_items(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while listting menu items: {e!s}"
            ) from e

    async def get_menu_item(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while getting menu item: {e!s}"
            ) from e

    async def update_menu_item(self, payload: UpdateMenuItem) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while updating menu item: {e!s}"
            ) from e

    async def delete_menu_item(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while deleting menu item: {e!s}"
            ) from e

    async def change_availability(self, payload: ChangeAvailability) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while changing availability: {e!s}"
            ) from e

    async def get_public_menu(self) -> None:
        try:
            pass
        except SQLAlchemyError as e:
            raise RuntimeError(
                f"Database error occurred while getting public menu: {e!s}"
            ) from e
