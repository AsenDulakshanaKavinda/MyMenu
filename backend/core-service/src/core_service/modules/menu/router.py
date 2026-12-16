import uuid

from fastapi import APIRouter, Depends, Query, Response, status

from core_service.auth.user import get_current_user
from core_service.modules.menu.handlers import MenuHandler
from core_service.modules.menu.menu_dependencies import get_menu_handler
from core_service.modules.menu.schemas import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
    MenuItemAvailabilityUpdate,
    MenuItemCreate,
    MenuItemResponse,
    MenuItemUpdate,
    PublicMenuResponse,
)

menu_router = APIRouter(tags=["Menu"])


# Categories
@menu_router.post(
    "/restaurants/{restaurant_id}/menu/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    restaurant_id: uuid.UUID,
    data: CategoryCreate,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.create_category(
        restaurant_id,
        current_user.id,
        data,
    )


@menu_router.get(
    "/restaurants/{restaurant_id}/menu/categories",
    response_model=list[CategoryResponse],
)
async def list_categories(
    restaurant_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.list_categories(
        restaurant_id,
        current_user.id,
    )


@menu_router.patch(
    "/restaurants/{restaurant_id}/menu/categories/{category_id}",
    response_model=CategoryResponse,
)
async def update_category(
    restaurant_id: uuid.UUID,
    category_id: uuid.UUID,
    data: CategoryUpdate,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.update_category(
        restaurant_id,
        current_user.id,
        category_id,
        data,
    )


@menu_router.delete(
    "/restaurants/{restaurant_id}/menu/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_category(
    restaurant_id: uuid.UUID,
    category_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    await handler.delete_category(
        restaurant_id,
        current_user.id,
        category_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Menu items
@menu_router.post(
    "/restaurants/{restaurant_id}/menu/items",
    response_model=MenuItemResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_menu_item(
    restaurant_id: uuid.UUID,
    data: MenuItemCreate,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.create_menu_item(
        restaurant_id,
        current_user.id,
        data,
    )


@menu_router.get(
    "/restaurants/{restaurant_id}/menu/items",
    response_model=list[MenuItemResponse],
)
async def list_menu_items(
    restaurant_id: uuid.UUID,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    category_id: uuid.UUID | None = None,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.list_menu_items(
        restaurant_id,
        current_user.id,
        skip,
        limit,
        category_id,
    )


@menu_router.get(
    "/restaurants/{restaurant_id}/menu/items/{item_id}",
    response_model=MenuItemResponse,
)
async def get_menu_item(
    restaurant_id: uuid.UUID,
    item_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.get_menu_item(
        restaurant_id,
        current_user.id,
        item_id,
    )


@menu_router.patch(
    "/restaurants/{restaurant_id}/menu/items/{item_id}",
    response_model=MenuItemResponse,
)
async def update_menu_item(
    restaurant_id: uuid.UUID,
    item_id: uuid.UUID,
    data: MenuItemUpdate,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.update_menu_item(
        restaurant_id,
        current_user.id,
        item_id,
        data,
    )


@menu_router.delete(
    "/restaurants/{restaurant_id}/menu/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_menu_item(
    restaurant_id: uuid.UUID,
    item_id: uuid.UUID,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    await handler.delete_menu_item(
        restaurant_id,
        current_user.id,
        item_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@menu_router.patch(
    "/restaurants/{restaurant_id}/menu/items/{item_id}/availability",
    response_model=MenuItemResponse,
)
async def change_availability(
    restaurant_id: uuid.UUID,
    item_id: uuid.UUID,
    data: MenuItemAvailabilityUpdate,
    current_user=Depends(get_current_user),
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.change_availability(
        restaurant_id,
        current_user.id,
        item_id,
        data.is_available,
    )


# Public menu
@menu_router.get(
    "/public/restaurants/{slug}",
    response_model=PublicMenuResponse,
)
async def get_public_menu(
    slug: str,
    handler: MenuHandler = Depends(get_menu_handler),
):
    return await handler.get_public_menu(slug)
