import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import utcnow

if TYPE_CHECKING:
    from app.models.provider import ProviderProfile


class Category(Base):
    """One of the three kinds of help: Mechanic, Plumbing, Electrical."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True, index=True)  # used in URLs
    icon: Mapped[str] = mapped_column(String(40))  # icon name the frontend maps to an SVG

    services: Mapped[list["Service"]] = relationship(back_populates="category")


class PriceUnit(str, enum.Enum):
    fixed = "fixed"  # one price for the job, e.g. KES 1,500
    hourly = "hourly"  # per hour, e.g. KES 800/hr


class Service(Base):
    """A specific job a provider offers, e.g. 'Unclog drain or toilet' for KES 1,500."""

    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("provider_profiles.id", ondelete="CASCADE"), index=True
    )
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    price: Mapped[int] = mapped_column(Integer)  # whole Kenyan shillings, no cents
    price_unit: Mapped[PriceUnit] = mapped_column(Enum(PriceUnit), default=PriceUnit.fixed)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)  # provider can switch it off
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    provider: Mapped["ProviderProfile"] = relationship(back_populates="services")
    category: Mapped[Category] = relationship(back_populates="services")