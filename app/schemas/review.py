
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.models import PriceUnit
from app.schemas.common import example


class ReviewCreate(BaseModel):
    model_config = example({"rating": 4, "comment": "Arrived on time and fixed the sink properly."})

    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class ReviewOut(BaseModel):
    model_config = example(
        {"id": 3, "rating": 4, "comment": "Arrived on time and fixed the sink properly.",
         "customer_name": "Amina K.", "service_name": "Unclog drain or toilet", "created_at": "2026-12-15T15:00:00Z"}
    )

    id: int
    rating: int
    comment: str | None = None
    customer_name: str
    service_name: str
    created_at: datetime


class FavouriteCreate(BaseModel):
    """Save a provider OR a service: send exactly one of the two ids."""

    model_config = example({"provider_id": 1})

    provider_id: int | None = None
    service_id: int | None = None

    @model_validator(mode="after")
    def _exactly_one(self):
        if (self.provider_id is None) == (self.service_id is None):
            raise ValueError("Send either provider_id or service_id")
        return self


class SavedProvider(BaseModel):
    model_config = example({"id": 1, "business_name": "Juma Plumbing Works", "town": "Westlands", "rating_avg": 4.8, "rating_count": 63})

    id: int
    business_name: str
    town: str
    rating_avg: float
    rating_count: int


class SavedService(BaseModel):
    model_config = example({"id": 1, "name": "Unclog drain or toilet", "price": 1500, "price_unit": "fixed",
                            "provider_id": 1, "provider_name": "Juma Plumbing Works"})

    id: int
    name: str
    price: int
    price_unit: PriceUnit
    provider_id: int
    provider_name: str


class FavouriteOut(BaseModel):
    model_config = example(
        {"id": 7, "kind": "provider", "provider": SavedProvider.model_config["json_schema_extra"]["example"],
         "service": None, "created_at": "2026-12-15T10:00:00Z"}
    )

    id: int
    kind: Literal["provider", "service"]
    provider: SavedProvider | None = None
    service: SavedService | None = None
    created_at: datetime
