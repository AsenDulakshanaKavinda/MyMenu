import uuid
from datetime import datetime, timezone

from sqlalchemy import exists, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.tables.models import DiningTable, GuestSession, TableQRCode


class DiningTableRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, table: DiningTable) -> DiningTable:
        self.db.add(table)
        await self.db.flush()
        await self.db.refresh(table)
        return table

    async def list_by_restaurant(
        self,
        restaurant_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> list[DiningTable]:
        query = (
            select(DiningTable)
            .where(DiningTable.restaurant_id == restaurant_id)
            .order_by(DiningTable.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
    ) -> DiningTable | None:
        query = select(DiningTable).where(
            DiningTable.id == table_id,
            DiningTable.restaurant_id == restaurant_id,
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def update(self, table: DiningTable) -> DiningTable:
        await self.db.flush()
        await self.db.refresh(table)
        return table

    async def delete(self, table: DiningTable) -> None:
        table.is_active = False
        await self.db.flush()

    async def exists_by_number(
        self,
        restaurant_id: uuid.UUID,
        table_number: str,
    ) -> bool:
        query = select(
            exists().where(
                DiningTable.restaurant_id == restaurant_id,
                DiningTable.table_number == table_number,
            )
        )

        result = await self.db.execute(query)
        return result.scalar_one()


class TableQRCodeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, qr_code: TableQRCode) -> TableQRCode:
        self.db.add(qr_code)
        await self.db.flush()
        await self.db.refresh(qr_code)
        return qr_code

    async def get_by_token_hash(
        self,
        token_hash: bytes,
    ) -> TableQRCode | None:
        query = select(TableQRCode).where(
            TableQRCode.token_hash == token_hash,
            TableQRCode.is_active.is_(True),
            TableQRCode.revoked_at.is_(None),
            (
                (TableQRCode.expires_at.is_(None))
                | (TableQRCode.expires_at > datetime.now(timezone.utc))
            ),
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_active_by_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
    ) -> TableQRCode | None:
        now = datetime.now(timezone.utc)

        query = (
            select(TableQRCode)
            .where(
                TableQRCode.restaurant_id == restaurant_id,
                TableQRCode.table_id == table_id,
                TableQRCode.is_active.is_(True),
                TableQRCode.revoked_at.is_(None),
                ((TableQRCode.expires_at.is_(None)) | (TableQRCode.expires_at > now)),
            )
            .order_by(TableQRCode.created_at.desc())
            .limit(1)
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def revoke(self, qr_code: TableQRCode) -> None:
        qr_code.is_active = False
        qr_code.revoked_at = datetime.now(timezone.utc)
        await self.db.flush()

    async def revoke_active_by_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
    ) -> None:
        query = (
            update(TableQRCode)
            .where(
                TableQRCode.restaurant_id == restaurant_id,
                TableQRCode.table_id == table_id,
                TableQRCode.is_active.is_(True),
                TableQRCode.revoked_at.is_(None),
            )
            .values(
                is_active=False,
                revoked_at=func.now(),
            )
        )

        await self.db.execute(query)
        await self.db.flush()


class TableSessionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, session: GuestSession) -> GuestSession:
        self.db.add(session)
        await self.db.flush()
        await self.db.refresh(session)
        return session

    async def get_by_id(
        self,
        restaurant_id: uuid.UUID,
        session_id: uuid.UUID,
    ) -> GuestSession | None:
        query = select(GuestSession).where(
            GuestSession.id == session_id,
            GuestSession.restaurant_id == restaurant_id,
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_token_hash(
        self,
        token_hash: bytes,
    ) -> GuestSession | None:
        query = select(GuestSession).where(
            GuestSession.token_hash == token_hash,
            GuestSession.status == "active",
            GuestSession.expires_at > func.now(),
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def revoke(self, session: GuestSession) -> None:
        session.status = "revoked"
        await self.db.flush()

    async def expire_sessions(self) -> int:
        query = (
            update(GuestSession)
            .where(
                GuestSession.status == "active",
                GuestSession.expires_at <= func.now(),
            )
            .values(status="expired")
        )

        result = await self.db.execute(query)
        await self.db.flush()
        return result.rowcount or 0
