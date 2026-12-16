from datetime import datetime, timezone

from pydantic import BaseModel, Field, model_validator

from app.models import BookingStatus, PriceUnit, Urgency
from app.schemas.common import example


class BookingCreate(BaseModel):
    model_config = example(
        {"service_id": 1, "urgency": "today", "scheduled_for": None,
         "address": "Othaya Rd, Kileleshwa, Apt 4B", "notes": "Kitchen sink is completely blocked"}
    )

    service_id: int
    urgency: Urgency = Urgency.today
    scheduled_for: datetime | None = None
    address: str = Field(min_length=5, max_length=255)
    notes: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def _time_rules(self):
        if self.urgency == Urgency.scheduled:
            if self.scheduled_for is None:
                raise ValueError("Pick a date and time for a scheduled booking")
            when = self.scheduled_for if self.scheduled_for.tzinfo else self.scheduled_for.replace(tzinfo=timezone.utc)
            if when <= datetime.now(timezone.utc):
                raise ValueError("The booking time must be in the future")
        return self


class StatusChange(BaseModel):
    model_config = example({"status": "accepted"})

    status: BookingStatus


class Availability(BaseModel):
    model_config = example({"is_available": False})

    is_available: bool


class BookingService(BaseModel):
    model_config = example({"id": 1, "name": "Unclog drain or toilet", "price_unit": "fixed"})

    id: int
    name: str
    price_unit: PriceUnit


class BookingProvider(BaseModel):
    model_config = example({"id": 1, "business_name": "Juma Plumbing Works", "town": "Westlands"})

    id: int
    business_name: str
    town: str


class BookingCustomer(BaseModel):
    model_config = example({"id": 3, "full_name": "Brian Mbithi", "phone": "+254 712 345 678"})

    id: int
    full_name: str
    phone: str | None = None


class BookingOut(BaseModel):
    model_config = example(
        {
            "id": 12, "status": "pending", "urgency": "emergency", "scheduled_for": None,
            "address": "Othaya Rd, Kileleshwa, Apt 4B", "notes": "Kitchen sink is completely blocked",
            "price_at_booking": 1500, "created_at": "2026-12-15T09:30:00Z",
            "service": BookingService.model_config["json_schema_extra"]["example"],
            "provider": BookingProvider.model_config["json_schema_extra"]["example"],
            "customer": BookingCustomer.model_config["json_schema_extra"]["example"],
            "reviewed": False, "next_steps": ["cancelled"],
        }
    )

    id: int
    status: BookingStatus
    urgency: Urgency
    scheduled_for: datetime | None = None
    address: str
    notes: str | None = None
    price_at_booking: int
    created_at: datetime
    service: BookingService
    provider: BookingProvider
    customer: BookingCustomer
    reviewed: bool = False
    next_steps: list[BookingStatus] = []