from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class BookingCreate(BaseModel):
    service_id: int
    scheduled_for: datetime
    address: str
    notes: str | None = None
    urgency: Literal["emergency", "today", "scheduled"] = "scheduled"


class BookingStatusUpdate(BaseModel):
    status: Literal[
        "accepted",
        "declined",
        "in_progress",
        "completed",
        "cancelled"
    ]


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    service_id: int
    provider_id: int
    scheduled_for: datetime
    address: str
    notes: str | None
    urgency: str
    status: str
    price_at_booking: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)