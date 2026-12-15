import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.catalogue import Service
from app.models.mixins import utcnow
from app.models.provider import ProviderProfile
from app.models.user import User

if TYPE_CHECKING:
    from app.models.review import Review


class Urgency(str, enum.Enum):
    emergency = "emergency"
    today = "today"
    scheduled = "scheduled"


class BookingStatus(str, enum.Enum):
    # pending → accepted → in_progress → completed
    # pending → declined (provider)    pending/accepted → cancelled (customer)
    pending = "pending"
    accepted = "accepted"
    in_progress = "in_progress"
    completed = "completed"
    declined = "declined"
    cancelled = "cancelled"


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"))
    provider_id: Mapped[int] = mapped_column(ForeignKey("provider_profiles.id"), index=True)
    scheduled_for: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    address: Mapped[str] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    urgency: Mapped[Urgency] = mapped_column(Enum(Urgency), default=Urgency.today)
    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus), default=BookingStatus.pending
    )
    price_at_booking: Mapped[int] = mapped_column(Integer)  # copied so later price changes don't affect it
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    customer: Mapped[User] = relationship()
    service: Mapped[Service] = relationship()
    provider: Mapped[ProviderProfile] = relationship()
    # The review left for this booking, if any (at most one).
    review: Mapped["Review | None"] = relationship(back_populates="booking", uselist=False)