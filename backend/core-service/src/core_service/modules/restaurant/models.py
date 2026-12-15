
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from core_service.database.base import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    description: Mapped[Optional[str]] = mapped_column(Text)

    phone: Mapped[Optional[str]] = mapped_column(String(30))
    email: Mapped[Optional[str]] = mapped_column(String(255))

    address_line1: Mapped[Optional[str]] = mapped_column(String(255))
    address_line2: Mapped[Optional[str]] = mapped_column(String(255))

    city: Mapped[Optional[str]] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(
        String(100),
        default="Sri Lanka",
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="LKR",
    )

    timezone: Mapped[str] = mapped_column(
        String(100),
        default="Asia/Colombo",
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class RestaurantMember(Base):
    __tablename__ = "memberships"

    __table_args__ = (
        UniqueConstraint(
            "restaurant_id",
            "user_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id"),
        nullable=False,
    )

    # References user in Go Auth Service.
    # No cross-service foreign key.
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
    )

    invited_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class RestaurantSettings(Base):
    __tablename__ = "restaurant_settings"

    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("restaurants.id"),
        primary_key=True,
    )

    accepting_orders: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    default_preparation_time_minutes: Mapped[int] = mapped_column(
        Integer,
        default=20,
    )

    allow_customer_cancellation: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    supported_languages: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        default=lambda: ["en", "si", "ta"],
    )

    tax_percentage: Mapped[float] = mapped_column(
        Numeric(5, 2),
        default=0,
    )
