from datetime import datetime

from pydantic import BaseModel, Field

from app.models import PriceUnit
from app.schemas.catalogue import CATEGORY, SERVICE, CategoryRef
from app.schemas.common import example

PROFILE = {
    "business_name": "Juma Plumbing Works",
    "bio": "Licensed plumber serving Westlands and Parklands. Same-day call-outs.",
    "town": "Westlands",
    "years_experience": 8,
}
PROVIDER = {
    "id": 1,
    **PROFILE,
    "full_name": "Juma Mwangi",
    "avatar_url": None,
    "is_verified": True,
    "is_available": True,
    "rating_avg": 4.8,
    "rating_count": 63,
}
PROVIDER_SERVICE = {"id": 1, **SERVICE, "is_active": True, "category": CATEGORY}


class ProviderProfileIn(BaseModel):
    model_config = example(PROFILE)

    business_name: str = Field(min_length=2, max_length=120)
    bio: str | None = Field(default=None, max_length=2000)
    town: str = Field(min_length=2, max_length=80)
    years_experience: int = Field(default=0, ge=0, le=60)


class ProviderServiceOut(BaseModel):
    model_config = example(PROVIDER_SERVICE)

    id: int
    name: str
    description: str | None = None
    price: int
    price_unit: PriceUnit
    is_active: bool
    category: CategoryRef


class ProviderOut(BaseModel):
    model_config = example(PROVIDER)

    id: int
    business_name: str
    bio: str | None = None
    town: str
    years_experience: int
    full_name: str | None = None
    avatar_url: str | None = None
    is_verified: bool
    is_available: bool
    rating_avg: float
    rating_count: int


class ProviderDetail(ProviderOut):
    model_config = example({**PROVIDER, "services": [PROVIDER_SERVICE]})

    services: list[ProviderServiceOut]


class ProviderAdminOut(ProviderOut):
    model_config = example(
        {**PROVIDER, "is_verified": False, "user_id": 4, "email": "juma@example.com", "created_at": "2026-12-15T09:00:00Z"}
    )

    user_id: int
    email: str
    created_at: datetime


class Verification(BaseModel):
    model_config = example({"is_verified": True})

    is_verified: bool
