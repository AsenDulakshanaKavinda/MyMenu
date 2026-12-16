from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from core_service.auth.user import get_current_user
from core_service.modules.restaurant.handlers import (
    RestaurantHandler,
    RestaurantMemberHandler,
    RestaurantSettingsHandler,
)
from core_service.modules.restaurant.restaurant_dependencies import (
    get_restaurant_handler,
    get_restaurant_member_handler,
    get_restaurant_settings_handler,
)
from core_service.modules.restaurant.schemas import (
    RestaurantCreate,
    RestaurantMemberInvite,
    RestaurantMemberResponse,
    RestaurantMemberRoleUpdate,
    RestaurantResponse,
    RestaurantSettingsResponse,
    RestaurantSettingsUpdate,
    RestaurantUpdate,
)

restaurants_router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"],
)


# Restaurant management
@restaurants_router.post(
    "/",
    response_model=RestaurantResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_restaurant(
    data: RestaurantCreate,
    current_user=Depends(get_current_user),
    handler: RestaurantHandler = Depends(get_restaurant_handler),
):
    return await handler.create_restaurant(
        data=data,
        owner_id=current_user.id,
    )


@restaurants_router.get(
    "/",
    response_model=list[RestaurantResponse],
)
async def list_users_restaurant(
    current_user=Depends(get_current_user),
    handler: RestaurantHandler = Depends(get_restaurant_handler),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return await handler.list_users_restaurant(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@restaurants_router.get(
    "/{restaurant_id}",
    response_model=RestaurantResponse,
)
async def get_restaurant(
    restaurant_id: UUID,
    current_user=Depends(get_current_user),
    handler: RestaurantHandler = Depends(get_restaurant_handler),
):
    return await handler.get_restaurant(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
    )


@restaurants_router.patch(
    "/{restaurant_id}",
    response_model=RestaurantResponse,
)
async def update_restaurant(
    restaurant_id: UUID,
    data: RestaurantUpdate,
    current_user=Depends(get_current_user),
    handler: RestaurantHandler = Depends(get_restaurant_handler),
):
    return await handler.update_restaurant(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
        data=data,
    )


@restaurants_router.delete(
    "/{restaurant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_restaurant(
    restaurant_id: UUID,
    current_user=Depends(get_current_user),
    handler: RestaurantHandler = Depends(get_restaurant_handler),
):
    await handler.delete_restaurant(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
    )


# Restaurant members / staff
@restaurants_router.get(
    "/{restaurant_id}/members",
    response_model=list[RestaurantMemberResponse],
)
async def list_staff(
    restaurant_id: UUID,
    current_user=Depends(get_current_user),
    handler: RestaurantMemberHandler = Depends(get_restaurant_member_handler),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return await handler.list_staff(
        restaurant_id=restaurant_id,
        actor_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@restaurants_router.post(
    "/{restaurant_id}/members",
    response_model=RestaurantMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def invite_staff(
    restaurant_id: UUID,
    data: RestaurantMemberInvite,
    current_user=Depends(get_current_user),
    handler: RestaurantMemberHandler = Depends(get_restaurant_member_handler),
):
    return await handler.invite_staff(
        restaurant_id=restaurant_id,
        user_id=data.user_id,
        role=data.role,
        invited_by=current_user.id,
    )


@restaurants_router.patch(
    "/{restaurant_id}/members/{member_id}",
    response_model=RestaurantMemberResponse,
)
async def change_role(
    restaurant_id: UUID,
    member_id: UUID,
    data: RestaurantMemberRoleUpdate,
    current_user=Depends(get_current_user),
    handler: RestaurantMemberHandler = Depends(get_restaurant_member_handler),
):
    return await handler.change_role(
        restaurant_id=restaurant_id,
        member_id=member_id,
        role=data.role,
        actor_id=current_user.id,
    )


@restaurants_router.delete(
    "/{restaurant_id}/members/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_staff(
    restaurant_id: UUID,
    member_id: UUID,
    current_user=Depends(get_current_user),
    handler: RestaurantMemberHandler = Depends(get_restaurant_member_handler),
):
    await handler.remove_staff(
        restaurant_id=restaurant_id,
        member_id=member_id,
        actor_id=current_user.id,
    )


# Restaurant settings
@restaurants_router.get(
    "/{restaurant_id}/settings",
    response_model=RestaurantSettingsResponse,
)
async def get_settings(
    restaurant_id: UUID,
    current_user=Depends(get_current_user),
    handler: RestaurantSettingsHandler = Depends(get_restaurant_settings_handler),
):
    return await handler.get_settings(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
    )


@restaurants_router.patch(
    "/{restaurant_id}/settings",
    response_model=RestaurantSettingsResponse,
)
async def update_settings(
    restaurant_id: UUID,
    data: RestaurantSettingsUpdate,
    current_user=Depends(get_current_user),
    handler: RestaurantSettingsHandler = Depends(get_restaurant_settings_handler),
):
    return await handler.update_settings(
        restaurant_id=restaurant_id,
        user_id=current_user.id,
        data=data,
    )
