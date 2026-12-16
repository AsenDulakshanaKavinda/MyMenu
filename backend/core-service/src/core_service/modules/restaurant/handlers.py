import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from core_service.modules.restaurant.models import (
    Restaurant,
    RestaurantMember,
    RestaurantSettings,
)
from core_service.modules.restaurant.repositories import (
    RestaurantMemberRepository,
    RestaurantRepository,
    RestaurantSettingsRepository,
)
from core_service.modules.restaurant.schemas import (
    RestaurantCreate,
    RestaurantSettingsUpdate,
    RestaurantUpdate,
)


class RestaurantHandler:
    def __init__(
        self,
        restaurant_repo: RestaurantRepository,
        member_repo: RestaurantMemberRepository,
        settings_repo: RestaurantSettingsRepository,
    ):
        self.restaurant_repo = restaurant_repo
        self.member_repo = member_repo
        self.settings_repo = settings_repo

    async def create_restaurant(
        self,
        data: RestaurantCreate,
        owner_id: uuid.UUID,
    ) -> Restaurant:
        if await self.restaurant_repo.exists_by_slug(data.slug):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Restaurant slug already exists",
            )

        restaurant = Restaurant(**data.model_dump())

        try:
            await self.restaurant_repo.create(restaurant)

            owner_membership = RestaurantMember(
                restaurant_id=restaurant.id,
                user_id=owner_id,
                role="owner",
                status="active",
                invited_by=owner_id,
            )
            await self.member_repo.create(owner_membership)

            default_settings = RestaurantSettings(
                restaurant_id=restaurant.id,
            )
            await self.settings_repo.create(default_settings)

            await self.restaurant_repo.db.commit()
            return restaurant

        except IntegrityError as exc:
            await self.restaurant_repo.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Could not create restaurant. Check for duplicate data.",
            ) from exc

        except Exception:
            await self.restaurant_repo.db.rollback()
            raise

    async def list_users_restaurant(
        self,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Restaurant]:
        return await self.restaurant_repo.list_by_user(
            user_id=user_id,
            skip=skip,
            limit=limit,
        )

    async def get_restaurant(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Restaurant:
        restaurant = await self.restaurant_repo.get_by_id(restaurant_id)

        if restaurant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant not found",
            )

        membership = await self.member_repo.get_active_membership(
            restaurant_id=restaurant_id,
            user_id=user_id,
        )

        if membership is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this restaurant",
            )

        return restaurant

    async def update_restaurant(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        data: RestaurantUpdate,
    ) -> Restaurant:
        restaurant = await self.get_restaurant(restaurant_id, user_id)

        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if membership.role not in ("owner", "manager"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot update this restaurant",
            )

        changes = data.model_dump(exclude_unset=True)

        for field, value in changes.items():
            setattr(restaurant, field, value)

        try:
            await self.restaurant_repo.update(restaurant)
            await self.restaurant_repo.db.commit()
            return restaurant
        except Exception:
            await self.restaurant_repo.db.rollback()
            raise

    async def delete_restaurant(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> bool:
        restaurant = await self.get_restaurant(restaurant_id, user_id)

        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if membership.role != "owner":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the restaurant owner can deactivate it",
            )

        try:
            await self.restaurant_repo.delete(restaurant)
            await self.restaurant_repo.db.commit()
            return True
        except Exception:
            await self.restaurant_repo.db.rollback()
            raise


class RestaurantMemberHandler:
    def __init__(
        self,
        member_repo: RestaurantMemberRepository,
        restaurant_repo: RestaurantRepository,
    ):
        self.member_repo = member_repo
        self.restaurant_repo = restaurant_repo

    async def _require_manager(
        self,
        restaurant_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> RestaurantMember:
        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            actor_id,
        )

        if membership is None or membership.role not in ("owner", "manager"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to manage restaurant staff",
            )

        return membership

    async def list_staff(
        self,
        restaurant_id: uuid.UUID,
        actor_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[RestaurantMember]:
        await self._require_manager(restaurant_id, actor_id)

        return await self.member_repo.list_by_restaurant(
            restaurant_id,
            skip,
            limit,
        )

    async def invite_staff(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
        invited_by: uuid.UUID,
    ) -> RestaurantMember:
        actor = await self._require_manager(restaurant_id, invited_by)

        if role == "owner":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only an existing owner can assign the owner role",
            )

        if actor.role != "owner" and role == "manager":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only an owner can invite a manager",
            )

        if await self.restaurant_repo.get_by_id(restaurant_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant not found",
            )

        existing = await self.member_repo.get_by_user(
            restaurant_id,
            user_id,
        )

        if existing is not None:
            if existing.status != "removed":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This user already has a membership",
                )

            existing.role = role
            existing.status = "invited"
            existing.invited_by = invited_by

            try:
                await self.member_repo.update(existing)
                await self.member_repo.db.commit()
                return existing
            except Exception:
                await self.member_repo.db.rollback()
                raise

        member = RestaurantMember(
            restaurant_id=restaurant_id,
            user_id=user_id,
            role=role,
            status="invited",
            invited_by=invited_by,
        )

        try:
            await self.member_repo.create(member)
            await self.member_repo.db.commit()
            return member
        except Exception:
            await self.member_repo.db.rollback()
            raise

    async def change_role(
        self,
        restaurant_id: uuid.UUID,
        member_id: uuid.UUID,
        role: str,
        actor_id: uuid.UUID,
    ) -> RestaurantMember:
        actor = await self._require_manager(restaurant_id, actor_id)

        member = await self.member_repo.get_by_id(
            restaurant_id,
            member_id,
        )

        if member is None or member.status == "removed":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant member not found",
            )

        if actor.role != "owner":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only an owner can change member roles",
            )

        if member.role == "owner" and role != "owner":
            owner_count = await self.member_repo.count_active_owners(
                restaurant_id,
            )

            if owner_count <= 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot demote the last restaurant owner",
                )

        member.role = role

        try:
            await self.member_repo.update(member)
            await self.member_repo.db.commit()
            return member
        except Exception:
            await self.member_repo.db.rollback()
            raise

    async def remove_staff(
        self,
        restaurant_id: uuid.UUID,
        member_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> bool:
        actor = await self._require_manager(restaurant_id, actor_id)

        member = await self.member_repo.get_by_id(
            restaurant_id,
            member_id,
        )

        if member is None or member.status == "removed":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant member not found",
            )

        if member.role == "owner":
            if actor.role != "owner":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only an owner can remove another owner",
                )

            owner_count = await self.member_repo.count_active_owners(
                restaurant_id,
            )

            if owner_count <= 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot remove the last restaurant owner",
                )

        try:
            await self.member_repo.delete(member)
            await self.member_repo.db.commit()
            return True
        except Exception:
            await self.member_repo.db.rollback()
            raise

class RestaurantSettingsHandler:
    def __init__(
        self,
        settings_repo: RestaurantSettingsRepository,
        restaurant_repo: RestaurantRepository,
        member_repo: RestaurantMemberRepository,
    ):
        self.settings_repo = settings_repo
        self.restaurant_repo = restaurant_repo
        self.member_repo = member_repo

    async def _require_member(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        allowed_roles: tuple[str, ...],
    ):
        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if membership is None or membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access these settings",
            )

        return membership

    async def get_settings(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> RestaurantSettings:
        await self._require_member(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        settings = await self.settings_repo.get_by_restaurant(restaurant_id)

        if settings is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant settings not found",
            )

        return settings

    async def update_settings(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        data: RestaurantSettingsUpdate,
    ) -> RestaurantSettings:
        await self._require_member(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        settings = await self.settings_repo.get_by_restaurant(restaurant_id)

        if settings is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Restaurant settings not found",
            )

        changes = data.model_dump(exclude_unset=True)

        for field, value in changes.items():
            setattr(settings, field, value)

        try:
            await self.settings_repo.update(settings)
            await self.settings_repo.db.commit()
            return settings
        except Exception:
            await self.settings_repo.db.rollback()
            raise
