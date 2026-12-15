import uuid

from sqlalchemy import delete, exists, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core_service.modules.tables.models import DiningTable, TableQRCode


class DiningTableRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        table: DiningTable,
    ) -> DiningTable:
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
            .where(
                DiningTable.restaurant_id == restaurant_id,
            )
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
            DiningTable.id == table_id, DiningTable.restaurant_id == restaurant_id
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def update(
        self,
        table: DiningTable,
    ) -> DiningTable | None:
        query = (
            update(DiningTable)
            .where(
                DiningTable.id == table.id,
                DiningTable.restaurant_id == table.restaurant_id,
            )
            .values(
                table_number=table.table_number,
                name=table.name,
                capacity=table.capacity,
                location=table.location,
                is_active=table.is_active,
                updated_at=func.now(),
            )
            .returning(DiningTable)
        )
        result = await self.db.execute(query)
        await self.db.commit()

        return result.scalar_one_or_none()

    async def delete(
        self,
        table: DiningTable,
    ) -> bool:
        query = delete(DiningTable).where(
            DiningTable.id == table.id,
            DiningTable.restaurant_id == table.restaurant_id,
        )
        result = await self.db.execute(query)
        await self.db.commit()

        return result.scalar_one_or_none() is None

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

    async def create(
        self,
        qr_code: TableQRCode,
    ) -> TableQRCode:
        self.db.add(qr_code)
        await self.db.flush()
        await self.db.refresh(qr_code)
        return qr_code

    async def get_by_token_hash(
        self,
        token_hash: bytes,
    ) -> TableQRCode | None:
        query = select(TableQRCode).where(TableQRCode.token_hash == token_hash)
        result = await self.db.execute(query)
        await self.db.commit()

        return result.scalar_one_or_none()

    async def get_active_by_table(
        self,
        restaurant_id: uuid.UUID,
        table_id: uuid.UUID,
    ) -> TableQRCode | None:
        query = (
            select(TableQRCode)
            .where(
                TableQRCode.restaurant_id == restaurant_id,
                TableQRCode.table_id == table_id,
                TableQRCode.is_active.is_(True),
                TableQRCode.revoked_at.is_(None),
            )
            .order_by(TableQRCode.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(query)

        return result.scalar_one_or_none()

    async def revoke(
        self,
        qr_code: TableQRCode,
    ) -> None:

        query = (
            update(TableQRCode)
            .where(
                TableQRCode.id == qr_code.id,
                TableQRCode.restaurant_id == qr_code.restaurant_id,
                TableQRCode.is_active.is_(True),
            )
            .values(
                is_active=False,
                revoked_at=func.now(),
            )
        )

        await self.db.execute(query)
        await self.db.commit()
