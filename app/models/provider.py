from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import utcnow

if TYPE_CHECKING:
    from app.models.catalogue import Service
    from app.models.user import User


class ProviderProfile(Base):
    __tablename__ = "provider_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    # unique=True makes this a one-to-one link: one profile per user.
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    business_name: Mapped[str] = mapped_column(String(120))
    bio: Mapped[str | None] = mapped_column(Text)
    town: Mapped[str] = mapped_column(String(80), index=True)  # e.g. "Westlands"
    years_experience: Mapped[int] = mapped_column(Integer, default=0)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)  # set by an admin
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)  # provider's on/off switch
    rating_avg: Mapped[float] = mapped_column(Float, default=0.0)  # kept up to date by reviews
    rating_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="provider_profile")
    services: Mapped[list["Service"]] = relationship(
        back_populates="provider", cascade="all, delete-orphan", order_by="Service.id"
    )

    # Convenience values the API returns without the frontend loading the user.
    @property
    def full_name(self) -> str | None:
        return self.user.full_name if self.user else None

    @property
    def avatar_url(self) -> str | None:
        return self.user.avatar_url if self.user else None