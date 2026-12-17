from pydantic import BaseModel, Field

from app.models import PriceUnit
from app.schemas.catalogue import CategoryRef
from app.schemas.common import example

_PROFILE_EXAMPLE = {
    "business_name": "Juma Plumbing Works",
    "bio": "Licensed plumber serving Westlands and Parklands. Same-day call-outs.",
    "town": "Westlands",
    "years_experience": 8,
}


class ProviderProfileIn(BaseModel):
    """Body for PUT /providers/me: create or update your own provider profile."""

    model_config = example(_PROFILE_EXAMPLE)

    business_name: str = Field(min_length=2, max_length=120)
    bio: str | None = Field(default=None, max_length=2000)
    town: str = Field(min_length=2, max_length=80)
    years_experience: int = Field(default=0, ge=0, le=60)


class ProviderServiceOut(BaseModel):
    """A service as listed on a provider's own page (provider info not repeated)."""

    model_config = example(
        {
            "id": 1,
            "name": "Unclog drain or toilet",
            "description": "Clearing blocked sinks, showers and toilets.",
            "price": 1500,
            "price_unit": "fixed",
            "is_active": True,
            "category": {"id": 2, "name": "Plumbing", "slug": "plumbing"},
        }
    )

    id: int
    name: str
    description: str | None = None
    price: int
    price_unit: PriceUnit
    is_active: bool
    category: CategoryRef


_PROVIDER_OUT = {
    "id": 1,
    **_PROFILE_EXAMPLE,
    "full_name": "Juma Mwangi",
    "avatar_url": None,
    "is_verified": True,
    "is_available": True,
    "rating_avg": 4.8,
    "rating_count": 63,
}


class ProviderOut(BaseModel):
    """Provider card data: used for lists such as 'Top rated near you'."""

    model_config = example(_PROVIDER_OUT)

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
    """Full profile page: the provider plus their services."""

    model_config = example(
        {**_PROVIDER_OUT, "services": [ProviderServiceOut.model_config["json_schema_extra"]["example"]]}
    )

    services: list[ProviderServiceOut]