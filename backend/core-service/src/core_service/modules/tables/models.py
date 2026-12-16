
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    LargeBinary,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core_service.database.base import Base


class DiningTable(Base):
    __tablename__ = "dining_tables"

    __table_args__ = (
        UniqueConstraint(
            "restaurant_id",
            "table_number",
            name="uq_dining_tables_restaurant_number",
        ),
        UniqueConstraint(
            "restaurant_id",
            "id",
            name="uq_dining_tables_restaurant_id_id",
        ),
        CheckConstraint(
            "capacity > 0",
            name="ck_dining_tables_capacity_positive",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    table_number: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    capacity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=4,
    )

    location: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    restaurant = relationship(
        "Restaurant",
        back_populates="tables",
    )

    qr_codes = relationship(
        "TableQRCode",
        back_populates="table",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    guest_sessions = relationship(
        "GuestSession",
        back_populates="table",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class TableQRCode(Base):
    __tablename__ = "table_qr_codes"

    __table_args__ = (
        UniqueConstraint(
            "token_hash",
            name="uq_table_qr_codes_token_hash",
        ),
        ForeignKeyConstraint(
            ["restaurant_id", "table_id"],
            ["dining_tables.restaurant_id", "dining_tables.id"],
            ondelete="CASCADE",
            name="fk_table_qr_codes_restaurant_table",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    table_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    # SHA-256 digest of the raw QR token (32 bytes).
    token_hash: Mapped[bytes] = mapped_column(
        LargeBinary(32),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    table = relationship(
        "DiningTable",
        back_populates="qr_codes",
    )


class GuestSession(Base):
    __tablename__ = "guest_sessions"

    __table_args__ = (
        UniqueConstraint(
            "token_hash",
            name="uq_guest_sessions_token_hash",
        ),
        ForeignKeyConstraint(
            ["restaurant_id", "table_id"],
            ["dining_tables.restaurant_id", "dining_tables.id"],
            ondelete="CASCADE",
            name="fk_guest_sessions_restaurant_table",
        ),
        CheckConstraint(
            "status IN ('active', 'revoked', 'expired')",
            name="ck_guest_sessions_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    table_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    # SHA-256 digest of the raw guest-session token (32 bytes).
    token_hash: Mapped[bytes] = mapped_column(
        LargeBinary(32),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="active",
        server_default="active",
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    table = relationship(
        "DiningTable",
        back_populates="guest_sessions",
    )
