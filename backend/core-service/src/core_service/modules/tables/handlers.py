import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from core_service.modules.restaurant.models import RestaurantMember
from core_service.modules.restaurant.repositories import RestaurantMemberRepository
from core_service.modules.tables.models import (
    DiningTable,
    GuestSession,
    TableQRCode,
)
from core_service.modules.tables.repositories import (
    DiningTableRepository,
    TableQRCodeRepository,
    TableSessionRepository,
)
from core_service.modules.tables.schemas import (
    DiningTableCreate,
    DiningTableUpdate,
)


class TableHandler:
    def __init__(
        self,
        db,
        table_repo: DiningTableRepository,
        qr_repo: TableQRCodeRepository,
        session_repo: TableSessionRepository,
        member_repo: RestaurantMemberRepository,
        customer_base_url: str,
    ):
        self.db = db
        self.table_repo = table_repo
        self.qr_repo = qr_repo
        self.session_repo = session_repo
        self.member_repo = member_repo
        self.customer_base_url = customer_base_url.rstrip("/")

    async def _require_staff(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        allowed_roles: tuple[str, ...] = ("owner", "manager", "staff"),
    ) -> RestaurantMember:
        membership = await self.member_repo.get_active_membership(
            restaurant_id,
            user_id,
        )

        if membership is None or membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to manage these tables",
            )

        return membership

    async def create_table(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        data: DiningTableCreate,
    ) -> DiningTable:
        await self._require_staff(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        if await self.table_repo.exists_by_number(
            restaurant_id,
            data.table_number,
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A table with this number already exists",
            )

        table = DiningTable(
            restaurant_id=restaurant_id,
            **data.model_dump(),
        )

        try:
            await self.table_repo.create(table)
            await self.db.commit()
            return table
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Table number already exists",
            ) from exc
        except Exception:
            await self.db.rollback()
            raise

    async def list_tables(
        self,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[DiningTable]:
        await self._require_staff(restaurant_id, user_id)

        return await self.table_repo.list_by_restaurant(
            restaurant_id,
            skip,
            limit,
        )

    async def get_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> DiningTable:
        await self._require_staff(restaurant_id, user_id)

        table = await self.table_repo.get_by_id(
            restaurant_id,
            table_id,
        )

        if table is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Table not found",
            )

        return table

    async def update_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
        user_id: uuid.UUID,
        data: DiningTableUpdate,
    ) -> DiningTable:
        await self._require_staff(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        table = await self.table_repo.get_by_id(
            restaurant_id,
            table_id,
        )

        if table is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Table not found",
            )

        changes = data.model_dump(exclude_unset=True)

        new_number = changes.get("table_number")
        if (
            new_number is not None
            and new_number != table.table_number
            and await self.table_repo.exists_by_number(
                restaurant_id,
                new_number,
            )
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A table with this number already exists",
            )

        for field, value in changes.items():
            setattr(table, field, value)

        try:
            await self.table_repo.update(table)
            await self.db.commit()
            return table
        except Exception:
            await self.db.rollback()
            raise

    async def delete_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        await self._require_staff(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        table = await self.table_repo.get_by_id(
            restaurant_id,
            table_id,
        )

        if table is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Table not found",
            )

        try:
            await self.table_repo.delete(table)

            # Revoke QR codes so they cannot create new guest sessions.
            await self.qr_repo.revoke_active_by_table(
                restaurant_id,
                table_id,
            )

            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def generate_qr_code(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> dict:
        await self._require_staff(
            restaurant_id,
            user_id,
            ("owner", "manager"),
        )

        table = await self.table_repo.get_by_id(
            restaurant_id,
            table_id,
        )

        if table is None or not table.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Active table not found",
            )

        # Revoke the previous QR token before issuing a replacement.
        try:
            await self.qr_repo.revoke_active_by_table(
                restaurant_id,
                table_id,
            )

            raw_token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(raw_token.encode("utf-8")).digest()

            qr_code = TableQRCode(
                restaurant_id=restaurant_id,
                table_id=table_id,
                token_hash=token_hash,
                is_active=True,
                # QR remains valid until explicitly revoked.
                expires_at=None,
            )

            await self.qr_repo.create(qr_code)
            await self.db.commit()

            return {
                "table_id": table_id,
                "restaurant_id": restaurant_id,
                "qr_url": f"{self.customer_base_url}/scan?token={raw_token}",
                "expires_at": None,
            }

        except Exception:
            await self.db.rollback()
            raise

    async def exchange_qr_token_for_guest_session(
        self,
        raw_qr_token: str,
    ) -> dict:
        qr_hash = hashlib.sha256(raw_qr_token.encode("utf-8")).digest()

        qr_code = await self.qr_repo.get_by_token_hash(qr_hash)

        if qr_code is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired QR code",
            )

        table = await self.table_repo.get_by_id(
            qr_code.restaurant_id,
            qr_code.table_id,
        )

        if table is None or not table.is_active:
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This table is no longer available",
            )

        raw_session_token = secrets.token_urlsafe(32)
        session_hash = hashlib.sha256(raw_session_token.encode("utf-8")).digest()

        expires_at = datetime.now(timezone.utc) + timedelta(hours=2)

        guest_session = GuestSession(
            restaurant_id=qr_code.restaurant_id,
            table_id=qr_code.table_id,
            token_hash=session_hash,
            status="active",
            expires_at=expires_at,
        )

        try:
            await self.session_repo.create(guest_session)
            await self.db.commit()

            return {
                "id": guest_session.id,
                "restaurant_id": guest_session.restaurant_id,
                "table_id": guest_session.table_id,
                "session_token": raw_session_token,
                "expires_at": guest_session.expires_at,
            }
        except Exception:
            await self.db.rollback()
            raise

    async def get_table_session(
        self,
        restaurant_id: uuid.UUID,
        session_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> GuestSession:
        await self._require_staff(restaurant_id, user_id)

        session = await self.session_repo.get_by_id(
            restaurant_id,
            session_id,
        )

        if session is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Table session not found",
            )

        if session.status != "active" or session.expires_at <= datetime.now(
            timezone.utc
        ):
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="Table session has expired or been revoked",
            )

        return session
